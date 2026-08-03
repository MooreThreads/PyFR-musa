#!/workspace/.gluon/pyfr-c1-env/bin/python3.12
"""Validate and compare two complete retained C2R3 CPU oracle roots."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import h5py
import numpy as np


MESH_SHA256 = '946d15ced26516df201920a55b1f03b10258febed70c18002b15caad1752a6ae'
CONFIG_SHA256 = '5fee93625ccd897119c0c04e0726d9d156328969dcc646c83f04a818341e1fb4'
FIELDS = ('rho', 'rhou', 'rhov', 'E')
TIMES = tuple(range(0, 101, 10))


def digest(path):
    hasher = hashlib.sha256()
    with path.open('rb') as src:
        while chunk := src.read(1 << 20):
            hasher.update(chunk)
    return hasher.hexdigest()


def require_digest(path, expected, label):
    actual = digest(path)
    if actual != expected:
        raise SystemExit(f'{label} SHA-256 {actual} != {expected}')
    return actual


def scalar_bytes(dataset):
    value = dataset[()]
    if isinstance(value, bytes):
        return value
    if isinstance(value, np.ndarray):
        return value.tobytes()
    return str(value).encode()


def read_exit(root):
    path = root / 'run.exit'
    try:
        value = path.read_text().strip()
    except FileNotFoundError:
        raise SystemExit(f'missing exit receipt: {path}') from None
    if value != '0':
        raise SystemExit(f'nonzero or invalid exit receipt in {path}: {value!r}')
    return digest(path)


def read_residual(path):
    with path.open(newline='') as src:
        reader = csv.DictReader(src)
        if tuple(reader.fieldnames or ()) != ('t', *FIELDS):
            raise SystemExit(f'{path}: invalid residual header {reader.fieldnames!r}')
        rows = list(reader)

    if len(rows) != 2000:
        raise SystemExit(f'{path}: residual rows {len(rows)} != 2000')

    values = np.array([[float(row[name]) for name in ('t', *FIELDS)]
                       for row in rows], dtype=np.float64)
    if not np.isfinite(values).all():
        raise SystemExit(f'{path}: non-finite residual value')
    expected_t = np.arange(1, 2001, dtype=np.float64)*0.05
    if not np.allclose(values[:, 0], expected_t, rtol=0, atol=5e-12):
        raise SystemExit(f'{path}: residual times are not steps 10..20000')
    return values


def expected_solutions(root):
    expected = [root / f'euler-vortex-{time:.1f}.pyfrs' for time in TIMES]
    actual = sorted(root.glob('*.pyfrs'))
    if set(actual) != set(expected):
        missing = sorted(str(p) for p in set(expected) - set(actual))
        extra = sorted(str(p) for p in set(actual) - set(expected))
        raise SystemExit(f'{root}: solution-set mismatch; missing={missing} extra={extra}')
    return expected


def mesh_uuid(path):
    with h5py.File(path, 'r') as data:
        key = 'mesh-uuid' if 'mesh-uuid' in data else 'mesh_uuid'
        if key not in data:
            raise SystemExit(f'{path}: missing mesh UUID')
        return scalar_bytes(data[key])


def compare_solution(path_a, path_b, expected_uuid):
    result = {}
    with h5py.File(path_a, 'r') as file_a, h5py.File(path_b, 'r') as file_b:
        for required in ('mesh-uuid', 'config', 'soln'):
            if required not in file_a or required not in file_b:
                raise SystemExit(f'{path_a} or {path_b}: missing {required!r}')
        if scalar_bytes(file_a['mesh-uuid']) != expected_uuid:
            raise SystemExit(f'{path_a}: mesh UUID does not match imported mesh')
        if scalar_bytes(file_b['mesh-uuid']) != expected_uuid:
            raise SystemExit(f'{path_b}: mesh UUID does not match imported mesh')
        if scalar_bytes(file_a['config']) != scalar_bytes(file_b['config']):
            raise SystemExit(f'{path_a} and {path_b}: embedded config mismatch')

        group_a, group_b = file_a['soln'], file_b['soln']
        names_a = sorted(name for name in group_a if not name.endswith('-idxs'))
        names_b = sorted(name for name in group_b if not name.endswith('-idxs'))
        if names_a != names_b or not names_a:
            raise SystemExit(f'{path_a} and {path_b}: element dataset mismatch')

        for field in FIELDS:
            max_abs = 0.0
            max_ref = 0.0
            location = None
            values = None
            for name in names_a:
                array_a = group_a[name][()]
                array_b = group_b[name][()]
                if array_a.shape != array_b.shape or array_a.dtype != array_b.dtype:
                    raise SystemExit(f'{name}: solution shape/dtype mismatch')
                if not array_a.dtype.names or 'soln' not in array_a.dtype.names:
                    raise SystemExit(f'{name}: missing nested soln field group')
                nested = array_a.dtype['soln']
                if not nested.names or tuple(nested.names) != FIELDS:
                    raise SystemExit(f'{name}: conserved fields {nested.names!r} != {FIELDS!r}')

                field_a = np.asarray(array_a['soln'][field])
                field_b = np.asarray(array_b['soln'][field])
                if not np.isfinite(field_a).all() or not np.isfinite(field_b).all():
                    raise SystemExit(f'{name}/{field}: non-finite solution value')
                diff = np.abs(field_a - field_b)
                local_flat = int(np.argmax(diff))
                local_max = float(diff.flat[local_flat])
                max_ref = max(max_ref, float(np.max(np.abs(field_a))))
                if location is None or local_max > max_abs:
                    max_abs = local_max
                    index = tuple(int(i) for i in np.unravel_index(local_flat, diff.shape))
                    location = {'dataset': name, 'index': index}
                    values = [float(field_a[index]), float(field_b[index])]
            result[field] = {'max_abs': max_abs, 'max_abs_reference': max_ref,
                             'location': location, 'values': values}
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mesh', type=Path)
    parser.add_argument('config', type=Path)
    parser.add_argument('run_a', type=Path)
    parser.add_argument('run_b', type=Path)
    args = parser.parse_args()

    require_digest(args.mesh, MESH_SHA256, 'imported mesh')
    require_digest(args.config, CONFIG_SHA256, 'effective config')
    expected_uuid = mesh_uuid(args.mesh)
    if args.run_a.resolve() == args.run_b.resolve():
        raise SystemExit('run roots must be distinct')

    result = {
        'mesh_sha256': MESH_SHA256,
        'config_sha256': CONFIG_SHA256,
        'run_exit_sha256': [read_exit(args.run_a), read_exit(args.run_b)],
        'stdout_sha256': [digest(args.run_a / 'stdout'), digest(args.run_b / 'stdout')],
        'stderr_sha256': [digest(args.run_a / 'stderr'), digest(args.run_b / 'stderr')],
        'solutions': {},
    }
    solutions_a = expected_solutions(args.run_a)
    solutions_b = expected_solutions(args.run_b)
    for path_a, path_b in zip(solutions_a, solutions_b):
        result['solutions'][path_a.name] = {
            'sha256': [digest(path_a), digest(path_b)],
            'fields': compare_solution(path_a, path_b, expected_uuid),
        }

    residual_a = read_residual(args.run_a / 'residual.csv')
    residual_b = read_residual(args.run_b / 'residual.csv')
    if not np.array_equal(residual_a[:, 0], residual_b[:, 0]):
        raise SystemExit('residual trajectories are not exactly time-aligned')
    residual = {}
    for index, field in enumerate(FIELDS, 1):
        diff = np.abs(residual_a[:, index] - residual_b[:, index])
        row = int(np.argmax(diff))
        residual[field] = {
            'max_abs': float(diff[row]),
            'max_abs_reference': float(np.max(np.abs(residual_a[:, index]))),
            'row': row + 1,
            'time': float(residual_a[row, 0]),
            'values': [float(residual_a[row, index]), float(residual_b[row, index])],
        }
    result['residual'] = {
        'sha256': [digest(args.run_a / 'residual.csv'),
                   digest(args.run_b / 'residual.csv')],
        'rows': 2000,
        'fields': residual,
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
