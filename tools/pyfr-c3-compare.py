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

CPU_ONLY_BACKEND_DEFAULTS = {
    'backend': {'annotate': 'False'},
    'backend-openmp': {'alignb': '64', 'n-soa': '1', 'schedule': 'static'},
}
MUSA_BACKEND_DEFAULTS = {
    'device-id': 'local-rank',
    'mpi-type': 'standard',
    'gimmik-nkerns': '8',
    'gimmik-nbench': '5',
    'mublas-nkerns': '512',
    'cflags': '',
}

CPU_ARCHIVE = Path(
    '/artifacts/pyfr-c2r4-full-cpu-oracle-env-20260804.tar.zst'
)
CPU_ARCHIVE_BYTES = 356902260
CPU_ARCHIVE_SHA256 = (
    'b37c09dafa94fe56cad637c804576c11de61c666373a78399cc886d0ab28a5cf'
)
GPU_ARCHIVE = Path(
    '/artifacts/pyfr-c3r1-gpu-run-evidence-20260804.tar.zst'
)
GPU_ARCHIVE_BYTES = 2166486
GPU_ARCHIVE_SHA256 = (
    'a18e477565e07711d74052e880d41229a7718637349bc59e671da8cc65443577'
)
ASSIGNED_DEVICE_SHA256 = (
    '8d44ec5579ac027c362021b99fcd9d93f94d67ee07b2298a64d31d06ffa6e01f'
)
TELEMETRY_SHA256 = (
    '38067522cca8587a83d5d98022adc2bed1ab0e262af4d20f56ea4c854f2568b6'
)
TELEMETRY_SUMMARY_SHA256 = (
    '2139d0ca7da96e5e055a594ff5a4250c7bbaaa6686ab4a15c8784d8e8c239f9f'
)
OUTPUT_INTEGRITY_SHA256 = (
    '39dc6c724d0fd17a39622e30cb568071dd3dccc8d69a1acce201b61f9138e8cf'
)
ASSIGNED_DEVICE = (
    '0, MTT S5000, e1fd70a2-fcb6-60e3-3cc4-bea59f512937\n'
)

digest = _c2['digest']
expected_solutions = _c2['expected_solutions']
input_identity = _c2['input_identity']
read_exit = _c2['read_exit']
read_residual = _c2['read_residual']
require_resolved_config = _c2['require_resolved_config']
scalar_bytes = _c2['scalar_bytes']


def _require_file(path, size, sha256, label):
    try:
        observed_size = path.stat().st_size
    except FileNotFoundError:
        raise SystemExit(f'{label} is missing: {path}') from None
    if observed_size != size:
        raise SystemExit(f'{label} bytes {observed_size} != {size}')
    observed_sha256 = digest(path)
    if observed_sha256 != sha256:
        raise SystemExit(f'{label} SHA-256 {observed_sha256} != {sha256}')
    return {'path': str(path), 'bytes': size, 'sha256': sha256}


def require_sealed_evidence(musa_run):
    root = musa_run.parent
    if root.name != 'pyfr-c3r1-native-musa-20260804':
        raise SystemExit(f'unexpected retained MUSA evidence root: {root}')

    result = {
        'cpu_archive': _require_file(
            CPU_ARCHIVE, CPU_ARCHIVE_BYTES, CPU_ARCHIVE_SHA256,
            'sealed CPU oracle/environment archive'
        ),
        'gpu_archive': _require_file(
            GPU_ARCHIVE, GPU_ARCHIVE_BYTES, GPU_ARCHIVE_SHA256,
            'sealed GPU evidence archive'
        ),
    }

    assigned = root / 'assigned-device.csv'
    result['assigned_device'] = _require_file(
        assigned, len(ASSIGNED_DEVICE.encode()), ASSIGNED_DEVICE_SHA256,
        'assigned-device receipt'
    )
    if assigned.read_text() != ASSIGNED_DEVICE:
        raise SystemExit('assigned-device receipt does not identify the '
                         'accepted physical S5000')

    telemetry = root / 'device-utilization.csv'
    result['telemetry'] = _require_file(
        telemetry, 6293, TELEMETRY_SHA256, 'device telemetry'
    )
    result['telemetry_summary'] = _require_file(
        root / 'telemetry-summary.txt', 131, TELEMETRY_SUMMARY_SHA256,
        'telemetry summary'
    )
    result['output_integrity'] = _require_file(
        root / 'output-integrity.txt', 993, OUTPUT_INTEGRITY_SHA256,
        'output-integrity receipt'
    )

    cache = musa_run / 'cache' / 'pyfr'
    cache_files = sorted(p for p in cache.rglob('*') if p.is_file())
    if (len(cache_files) != 19 or
            any(p.parent != cache / 'musa' or p.stat().st_size == 0
                for p in cache_files)):
        raise SystemExit('retained run does not have exactly 19 nonempty '
                         'native-MUSA cache entries and no fallback cache')
    result['native_musa_cache'] = {
        'directory': str(cache / 'musa'),
        'nonempty_files': len(cache_files),
        'fallback_cache_present': False,
    }
    return result


def _config_map(value, path):
    try:
        config = Inifile(value.decode())
        return {section: config.items(section)
                for section in config.sections()}
    except Exception as exc:
        raise SystemExit(f'{path}: invalid resolved config: {exc}') from None


def _require_effective_options(resolved, effective, path):
    for section in effective.sections():
        for option, expected in effective.items(section).items():
            try:
                observed = resolved.get(section, option)
            except Exception:
                raise SystemExit(f'{path}: resolved config missing '
                                 f'{section}/{option}') from None
            if observed != expected:
                raise SystemExit(f'{path}: resolved config {section}/{option} '
                                 f'{observed!r} != {expected!r}')


def _pop_expected_options(config, expected, path):
    for section, options in expected.items():
        observed = config.get(section, {})
        for option, value in options.items():
            if observed.get(option) != value:
                raise SystemExit(
                    f'{path}: expected backend representation '
                    f'{section}/{option}={value!r}, observed '
                    f'{observed.get(option)!r}'
                )
            observed.pop(option)

        if not observed:
            config.pop(section, None)


def _first_config_difference(cpu, musa):
    for section in sorted(cpu.keys() | musa.keys()):
        citems, mitems = cpu.get(section), musa.get(section)
        if citems is None or mitems is None:
            return section, None, citems, mitems
        for option in sorted(citems.keys() | mitems.keys()):
            if citems.get(option) != mitems.get(option):
                return section, option, citems.get(option), mitems.get(option)


def require_semantic_configs(cpu_value, musa_value, effective,
                             cpu_path='CPU', musa_path='MUSA'):
    """Require exact workload semantics with bounded backend defaults."""
    require_resolved_config(cpu_value, effective, cpu_path)

    cpu_resolved = Inifile(cpu_value.decode())
    musa_resolved = Inifile(musa_value.decode())
    _require_effective_options(cpu_resolved, effective, cpu_path)
    _require_effective_options(musa_resolved, effective, musa_path)

    cpu = _config_map(cpu_value, cpu_path)
    musa = _config_map(musa_value, musa_path)

    _pop_expected_options(cpu, CPU_ONLY_BACKEND_DEFAULTS, cpu_path)

    musa_backend = musa.get('backend-musa')
    if musa_backend != MUSA_BACKEND_DEFAULTS:
        raise SystemExit(
            f'{musa_path}: backend-musa options {musa_backend!r} != '
            f'{MUSA_BACKEND_DEFAULTS!r}'
        )
    musa.pop('backend-musa')

    if cpu != musa:
        section, option, cpu_value, musa_value = _first_config_difference(
            cpu, musa
        )
        key = section if option is None else f'{section}/{option}'
        raise SystemExit(
            f'{musa_path}: backend-neutral resolved config {key} '
            f'{musa_value!r} != CPU {cpu_value!r}'
        )

    return {
        'cpu_sha256': hashlib.sha256(cpu_value).hexdigest(),
        'musa_sha256': hashlib.sha256(musa_value).hexdigest(),
        'backend_neutral': 'exact section/option/value equality',
        'cpu_only_backend_defaults': CPU_ONLY_BACKEND_DEFAULTS,
        'musa_backend_defaults': MUSA_BACKEND_DEFAULTS,
    }


def read_solution(path, expected_uuid, effective, expected_time):
    with h5py.File(path, 'r') as src:
        for required in ('mesh-uuid', 'config', 'stats', 'soln'):
            if required not in src:
                raise SystemExit(f'{path}: missing {required!r}')
        if scalar_bytes(src['mesh-uuid']) != expected_uuid:
            raise SystemExit(f'{path}: mesh UUID does not match CPU input')
        config = scalar_bytes(src['config'])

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
    sealed_evidence = require_sealed_evidence(args.musa_run)
    identity = input_identity(args.source_msh, args.source_ini,
                              args.mesh, args.config)
    expected_uuid = identity['mesh']['uuid'].encode()
    effective = Inifile.load(str(args.config))
    if args.cpu_run.resolve() == args.musa_run.resolve():
        raise SystemExit('CPU and MUSA run roots must be distinct')

    cpu_paths = expected_solutions(args.cpu_run)
    musa_paths = expected_solutions(args.musa_run)
    result = {
        'sealed_evidence': sealed_evidence,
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
        config_semantics = require_semantic_configs(
            cpu['config'], musa['config'], effective, cpu_path, musa_path
        )
        if cpu['arrays'].keys() != musa['arrays'].keys():
            raise SystemExit(f'{musa_path}: element dataset names differ from CPU')

        per_time = {'sha256': {'cpu': digest(cpu_path),
                               'musa': digest(musa_path)},
                    'stats': {'cpu': cpu['stats'], 'musa': musa['stats']},
                    'resolved_config': config_semantics,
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
        'configuration': {
            'backend_neutral': 'exact section/option/value equality',
            'cpu_only_backend_defaults': CPU_ONLY_BACKEND_DEFAULTS,
            'musa_backend_defaults': MUSA_BACKEND_DEFAULTS,
            'unexpected_backend_configuration': 'unconditional failure',
        },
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
