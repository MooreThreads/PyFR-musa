#!/usr/bin/env python3
"""Bounded C2R4 CPU-oracle to native-MUSA correctness comparison."""

import argparse
import hashlib
import json
from pathlib import Path
import runpy

import h5py
import numpy as np

from pyfr.inifile import Inifile


_c2 = runpy.run_path(str(Path(__file__).with_name('pyfr-c2r3-compare.py')))

FIELDS = tuple(_c2['FIELDS'])
TIMES = tuple(_c2['TIMES'])
FIELD_ABS_FLOOR = 5e-11
FIELD_REL = 5e-9
RESIDUAL_ABS_FLOOR = 1e-10
RESIDUAL_REL = 1e-8

digest = _c2['digest']
expected_solutions = _c2['expected_solutions']
input_identity = _c2['input_identity']
read_exit = _c2['read_exit']
read_residual = _c2['read_residual']
require_resolved_config = _c2['require_resolved_config']
scalar_bytes = _c2['scalar_bytes']


def read_solution(path, expected_uuid, effective, expected_time):
    with h5py.File(path, 'r') as src:
        for required in ('mesh-uuid', 'config', 'stats', 'soln'):
            if required not in src:
                raise SystemExit(f'{path}: missing {required!r}')
        if scalar_bytes(src['mesh-uuid']) != expected_uuid:
            raise SystemExit(f'{path}: mesh UUID does not match CPU input')
        config = scalar_bytes(src['config'])
        require_resolved_config(config, effective, path)

        stats = Inifile(scalar_bytes(src['stats']).decode())
        tcurr = stats.getfloat('solver-time-integrator', 'tcurr')
        nsteps = stats.getint('solver-time-integrator', 'nsteps')
        accepted = stats.getint('solver-time-integrator', 'nacptsteps')
        rejected = stats.getint('solver-time-integrator', 'nrjctsteps')
        expected_steps = round(expected_time / 0.005)
        if not np.isclose(tcurr, expected_time, rtol=0, atol=5e-12):
            raise SystemExit(f'{path}: tcurr {tcurr} != {expected_time}')
        if nsteps != expected_steps or accepted != expected_steps or rejected != 0:
            raise SystemExit(
                f'{path}: steps total/accepted/rejected '
                f'{nsteps}/{accepted}/{rejected} != '
                f'{expected_steps}/{expected_steps}/0'
            )

        group = src['soln']
        names = sorted(name for name in group if not name.endswith('-idxs'))
        if not names:
            raise SystemExit(f'{path}: no solution element datasets')
        arrays = {}
        for name in names:
            array = group[name][()]
            if not array.dtype.names or 'soln' not in array.dtype.names:
                raise SystemExit(f'{path}/{name}: missing nested soln group')
            nested = array.dtype['soln']
            if not nested.names or set(nested.names) != set(FIELDS):
                raise SystemExit(
                    f'{path}/{name}: conserved fields {nested.names!r}'
                )
            arrays[name] = {}
            for field in FIELDS:
                values = np.asarray(array['soln'][field])
                if not np.isfinite(values).all():
                    raise SystemExit(f'{path}/{name}/{field}: non-finite value')
                arrays[name][field] = values

    return {
        'config': config,
        'stats': {
            'time': tcurr,
            'steps': nsteps,
            'accepted_steps': accepted,
            'rejected_steps': rejected,
        },
        'arrays': arrays,
    }


def compare(args):
    identity = input_identity(args.source_msh, args.source_ini,
                              args.mesh, args.config)
    expected_uuid = identity['mesh']['uuid'].encode()
    effective = Inifile.load(str(args.config))
    if args.cpu_run.resolve() == args.musa_run.resolve():
        raise SystemExit('CPU and MUSA run roots must be distinct')

    cpu_paths = expected_solutions(args.cpu_run)
    musa_paths = expected_solutions(args.musa_run)
    result = {
        'input_identity': identity,
        'run_exit_sha256': {
            'cpu': read_exit(args.cpu_run),
            'musa': read_exit(args.musa_run),
        },
        'stdout_sha256': {
            'cpu': digest(args.cpu_run / 'stdout'),
            'musa': digest(args.musa_run / 'stdout'),
        },
        'stderr_sha256': {
            'cpu': digest(args.cpu_run / 'stderr'),
            'musa': digest(args.musa_run / 'stderr'),
        },
        'solutions': {},
    }
    field_summary = {
        field: {'max_abs': -1.0, 'max_abs_reference': 0.0,
                'location': None, 'values': None}
        for field in FIELDS
    }

    for expected_time, cpu_path, musa_path in zip(TIMES, cpu_paths, musa_paths):
        cpu = read_solution(cpu_path, expected_uuid, effective, expected_time)
        musa = read_solution(musa_path, expected_uuid, effective, expected_time)
        if cpu['config'] != musa['config']:
            raise SystemExit(f'{musa_path}: resolved config differs from CPU')
        if cpu['arrays'].keys() != musa['arrays'].keys():
            raise SystemExit(f'{musa_path}: element dataset names differ from CPU')

        per_time = {'sha256': {'cpu': digest(cpu_path),
                               'musa': digest(musa_path)},
                    'stats': {'cpu': cpu['stats'], 'musa': musa['stats']},
                    'fields': {}}
        for field in FIELDS:
            time_max = -1.0
            time_location = time_values = None
            for name in cpu['arrays']:
                reference = cpu['arrays'][name][field]
                observed = musa['arrays'][name][field]
                if reference.shape != observed.shape or reference.dtype != observed.dtype:
                    raise SystemExit(
                        f'{musa_path}/{name}/{field}: shape or dtype differs from CPU'
                    )
                diff = np.abs(reference - observed)
                flat = int(np.argmax(diff))
                local_max = float(diff.flat[flat])
                field_summary[field]['max_abs_reference'] = max(
                    field_summary[field]['max_abs_reference'],
                    float(np.max(np.abs(reference)))
                )
                if local_max > time_max:
                    index = tuple(int(i) for i in np.unravel_index(flat, diff.shape))
                    time_max = local_max
                    time_location = {'dataset': name, 'index': index}
                    time_values = [float(reference[index]), float(observed[index])]
                if local_max > field_summary[field]['max_abs']:
                    index = tuple(int(i) for i in np.unravel_index(flat, diff.shape))
                    field_summary[field].update({
                        'max_abs': local_max,
                        'location': {'solution': cpu_path.name,
                                     'dataset': name, 'index': index},
                        'values': [float(reference[index]), float(observed[index])],
                    })
            per_time['fields'][field] = {
                'max_abs': time_max,
                'location': time_location,
                'values': time_values,
            }
        result['solutions'][cpu_path.name] = per_time

    all_fields_pass = True
    for field, summary in field_summary.items():
        limit = FIELD_ABS_FLOOR + FIELD_REL*summary['max_abs_reference']
        summary['upper_limit'] = limit
        summary['pass'] = summary['max_abs'] <= limit
        all_fields_pass &= summary['pass']
    result['field_summary'] = field_summary

    cpu_residual = read_residual(args.cpu_run / 'residual.csv')
    musa_residual = read_residual(args.musa_run / 'residual.csv')
    if not np.array_equal(cpu_residual[:, 0], musa_residual[:, 0]):
        raise SystemExit('MUSA residual trajectory is not exactly CPU-time-aligned')
    residual_fields = {}
    all_residuals_pass = True
    for column, field in enumerate(FIELDS, 1):
        diff = np.abs(cpu_residual[:, column] - musa_residual[:, column])
        row = int(np.argmax(diff))
        reference_max = float(np.max(np.abs(cpu_residual[:, column])))
        limit = RESIDUAL_ABS_FLOOR + RESIDUAL_REL*reference_max
        passed = float(diff[row]) <= limit
        all_residuals_pass &= passed
        residual_fields[field] = {
            'max_abs': float(diff[row]),
            'max_abs_reference': reference_max,
            'upper_limit': limit,
            'pass': passed,
            'row': row + 1,
            'time': float(cpu_residual[row, 0]),
            'values': [float(cpu_residual[row, column]),
                       float(musa_residual[row, column])],
        }
    result['residual'] = {
        'rows': 2000,
        'sha256': {'cpu': digest(args.cpu_run / 'residual.csv'),
                   'musa': digest(args.musa_run / 'residual.csv')},
        'fields': residual_fields,
    }
    result['frozen_contract'] = {
        'mapping': {
            'solution_group': 'soln',
            'element_datasets': 'exact p<order>-<element-type> names',
            'fields': list(FIELDS),
            'residual_columns': ['t', *FIELDS],
            'residual_alignment': 'exact t at accepted steps 10..20000',
        },
        'field_upper_limit': 'abs <= 5e-11 + 5e-9*max(abs(CPU oracle))',
        'residual_upper_limit': 'abs <= 1e-10 + 1e-8*max(abs(CPU residual))',
        'missing_or_nonfinite': 'unconditional failure',
    }
    result['pass'] = bool(all_fields_pass and all_residuals_pass)
    print(json.dumps(result, indent=2, sort_keys=True))
    if not result['pass']:
        raise SystemExit('frozen CPU-to-MUSA numerical limits failed')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('source_msh', type=Path)
    parser.add_argument('source_ini', type=Path)
    parser.add_argument('mesh', type=Path)
    parser.add_argument('config', type=Path)
    parser.add_argument('cpu_run', type=Path)
    parser.add_argument('musa_run', type=Path)
    compare(parser.parse_args())


if __name__ == '__main__':
    main()
