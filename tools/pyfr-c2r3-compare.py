#!/workspace/.gluon/pyfr-c1-env/bin/python3.12
"""Bounded semantic-input and full-run comparison for the PyFR CPU oracle."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import h5py
import numpy as np

from pyfr.inifile import Inifile


SOURCE_MSH_SHA256 = '72e7f0ac21c429cf6cc504bb2c22fa13014109cc51483669e604b5983a18c01d'
SOURCE_INI_SHA256 = '8573fcfa8ccd0704791c4efb0a88fb553a543f031b1efa98a66935c953dbd378'
EFFECTIVE_INI_SHA256 = '3eaa08989802ae41232d86ba6f971eff3f37284521076fe9e26c9bed9f61d3df'
NORMALIZED_CONFIG_SHA256 = '6fefdc98fc0e8c3642e71783afd3d34481f955e98def28056e3493c46154c274'
RESOLVED_CONFIG_SHA256 = '44fc79dcc6bd970b60ce988eaf3b7420d4794379891e429fdbb6b295ca2c79f8'
MESH_UUID = b'd507feef-742b-a6e3-f555-e6b4785a91ad'
MAPPED_MESH_SHA256 = 'fbaf8d14c760c4c1fb09b29171bb9f0fedb2bdf5d95540a180322e525f5e9648'
FIELDS = ('rho', 'rhou', 'rhov', 'E')
TIMES = tuple(range(0, 101, 10))
CPU_REPEAT_ABS = 0.0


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
    if isinstance(value, str):
        return value.encode()
    if isinstance(value, np.ndarray) and value.dtype.kind == 'S':
        return value.tobytes()
    raise SystemExit(f'{dataset.name}: expected a scalar byte string')


def array_bytes(value):
    array = np.asarray(value)
    if array.dtype.hasobject:
        return json.dumps(array.tolist(), sort_keys=True,
                          separators=(',', ':')).encode()
    return array.tobytes(order='C')


def mapped_mesh(mesh):
    datasets = {}
    overall = hashlib.sha256()
    with h5py.File(mesh, 'r') as src:
        if 'mesh-uuid' not in src:
            raise SystemExit(f'{mesh}: missing mesh-uuid')
        uuid = scalar_bytes(src['mesh-uuid'])
        if uuid != MESH_UUID:
            raise SystemExit(f'{mesh}: mesh UUID {uuid!r} != {MESH_UUID!r}')

        def visit(name, obj):
            if not isinstance(obj, h5py.Dataset):
                return
            value = obj[()]
            dtype = repr(obj.dtype.descr if obj.dtype.names else obj.dtype.str)
            attrs = []
            for key in sorted(obj.attrs):
                attr = np.asarray(obj.attrs[key])
                attrs.append({
                    'name': key,
                    'shape': list(attr.shape),
                    'dtype': repr(attr.dtype.descr if attr.dtype.names
                                  else attr.dtype.str),
                    'sha256': hashlib.sha256(array_bytes(attr)).hexdigest(),
                })
            record = {
                'shape': list(obj.shape),
                'dtype': dtype,
                'values_sha256': hashlib.sha256(array_bytes(value)).hexdigest(),
                'attrs': attrs,
            }
            encoded = json.dumps([name, record], sort_keys=True,
                                 separators=(',', ':')).encode()
            overall.update(encoded)
            datasets[name] = record

        src.visititems(visit)
        etypes = sorted(src['eles']) if 'eles' in src else []
        if not etypes:
            raise SystemExit(f'{mesh}: no element datasets')
        elements = {etype: len(src[f'eles/{etype}']) for etype in etypes}
        partitionings = sorted(src.get('partitionings', {}))
        if partitionings != ['1']:
            raise SystemExit(f'{mesh}: partitionings {partitionings!r} != ["1"]')

    result = {
        'uuid': uuid.decode(),
        'element_types': etypes,
        'element_counts': elements,
        'partitionings': partitionings,
        'datasets': datasets,
        'mapped_sha256': overall.hexdigest(),
    }
    if MAPPED_MESH_SHA256 and result['mapped_sha256'] != MAPPED_MESH_SHA256:
        raise SystemExit(f'{mesh}: mapped mesh SHA-256 '
                         f'{result["mapped_sha256"]} != {MAPPED_MESH_SHA256}')
    return result


def input_identity(source_msh, source_ini, mesh, config):
    require_digest(source_msh, SOURCE_MSH_SHA256, 'source MSH')
    require_digest(source_ini, SOURCE_INI_SHA256, 'source INI')
    require_digest(config, EFFECTIVE_INI_SHA256, 'effective INI')
    normalized = Inifile.load(str(config)).tostr().encode()
    normalized_hash = hashlib.sha256(normalized).hexdigest()
    if normalized_hash != NORMALIZED_CONFIG_SHA256:
        raise SystemExit(f'normalized config SHA-256 {normalized_hash} != '
                         f'{NORMALIZED_CONFIG_SHA256}')
    return {
        'source_msh': {'bytes': source_msh.stat().st_size,
                       'sha256': SOURCE_MSH_SHA256},
        'source_ini': {'bytes': source_ini.stat().st_size,
                       'sha256': SOURCE_INI_SHA256,
                       'contents': source_ini.read_text()},
        'effective_ini': {'bytes': config.stat().st_size,
                          'sha256': EFFECTIVE_INI_SHA256,
                          'contents': config.read_text()},
        'normalized_config': {'bytes': len(normalized),
                              'sha256': normalized_hash,
                              'contents': normalized.decode()},
        'derived_hdf5_sha256_nonidentity': digest(mesh),
        'mesh': mapped_mesh(mesh),
    }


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
        raise SystemExit(f'{root}: solution-set mismatch; '
                         f'missing={missing} extra={extra}')
    return expected


def parse_stats(data, path, expected_time):
    stats = Inifile(scalar_bytes(data['stats']).decode())
    time = stats.getfloat('solver-time-integrator', 'tcurr')
    steps = stats.getint('solver-time-integrator', 'nacptsteps')
    if not np.isclose(time, expected_time, rtol=0, atol=5e-12):
        raise SystemExit(f'{path}: recorded time {time} != {expected_time}')
    expected_steps = round(expected_time / 0.005)
    if steps != expected_steps:
        raise SystemExit(f'{path}: accepted steps {steps} != {expected_steps}')
    return {'time': time, 'accepted_steps': steps}


def require_resolved_config(value, effective, path):
    actual = hashlib.sha256(value).hexdigest()
    if actual != RESOLVED_CONFIG_SHA256:
        raise SystemExit(f'{path}: resolved config SHA-256 {actual} != '
                         f'{RESOLVED_CONFIG_SHA256}')
    resolved = Inifile(value.decode())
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
    return actual


def compare_solution(path_a, path_b, expected_uuid, effective_config,
                     expected_time):
    result = {}
    with h5py.File(path_a, 'r') as file_a, h5py.File(path_b, 'r') as file_b:
        for required in ('mesh-uuid', 'config', 'stats', 'soln'):
            if required not in file_a or required not in file_b:
                raise SystemExit(f'{path_a} or {path_b}: missing {required!r}')
        config_a = scalar_bytes(file_a['config'])
        config_b = scalar_bytes(file_b['config'])
        if config_a != config_b:
            raise SystemExit(f'{path_a} and {path_b}: resolved config mismatch')
        for path, data in ((path_a, file_a), (path_b, file_b)):
            if scalar_bytes(data['mesh-uuid']) != expected_uuid:
                raise SystemExit(f'{path}: mesh UUID does not match imported mesh')
            require_resolved_config(scalar_bytes(data['config']),
                                    effective_config, path)
        result['stats'] = [parse_stats(file_a, path_a, expected_time),
                           parse_stats(file_b, path_b, expected_time)]

        group_a, group_b = file_a['soln'], file_b['soln']
        names_a = sorted(name for name in group_a if not name.endswith('-idxs'))
        names_b = sorted(name for name in group_b if not name.endswith('-idxs'))
        if names_a != names_b or not names_a:
            raise SystemExit(f'{path_a} and {path_b}: element dataset mismatch')
        result['element_datasets'] = names_a

        for field in FIELDS:
            max_abs = max_ref = 0.0
            location = values = None
            for name in names_a:
                array_a, array_b = group_a[name][()], group_b[name][()]
                if array_a.shape != array_b.shape or array_a.dtype != array_b.dtype:
                    raise SystemExit(f'{name}: solution shape/dtype mismatch')
                if not array_a.dtype.names or 'soln' not in array_a.dtype.names:
                    raise SystemExit(f'{name}: missing nested soln field group')
                nested = array_a.dtype['soln']
                if not nested.names or set(nested.names) != set(FIELDS):
                    raise SystemExit(f'{name}: conserved fields {nested.names!r}')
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
                    index = tuple(int(i) for i in
                                  np.unravel_index(local_flat, diff.shape))
                    location = {'dataset': name, 'index': index}
                    values = [float(field_a[index]), float(field_b[index])]
            result[field] = {'max_abs': max_abs,
                             'max_abs_reference': max_ref,
                             'location': location, 'values': values}
            if max_abs > CPU_REPEAT_ABS:
                raise SystemExit(f'{path_a.name}/{field}: CPU repeat '
                                 f'{max_abs} > {CPU_REPEAT_ABS}')
    return result


def compare(args):
    identity = input_identity(args.source_msh, args.source_ini,
                              args.mesh, args.config)
    expected_uuid = identity['mesh']['uuid'].encode()
    effective_config = Inifile.load(str(args.config))
    if args.run_a.resolve() == args.run_b.resolve():
        raise SystemExit('run roots must be distinct')
    result = {
        'input_identity': identity,
        'run_exit_sha256': [read_exit(args.run_a), read_exit(args.run_b)],
        'stdout_sha256': [digest(args.run_a / 'stdout'),
                          digest(args.run_b / 'stdout')],
        'stderr_sha256': [digest(args.run_a / 'stderr'),
                          digest(args.run_b / 'stderr')],
        'solutions': {},
    }
    solutions_a, solutions_b = (expected_solutions(args.run_a),
                                expected_solutions(args.run_b))
    for expected_time, path_a, path_b in zip(TIMES, solutions_a, solutions_b):
        result['solutions'][path_a.name] = {
            'sha256': [digest(path_a), digest(path_b)],
            'fields': compare_solution(path_a, path_b, expected_uuid,
                                       effective_config, expected_time),
        }
    with h5py.File(solutions_a[-1], 'r') as final:
        resolved = scalar_bytes(final['config'])
    result['resolved_output_config'] = {
        'bytes': len(resolved), 'sha256': RESOLVED_CONFIG_SHA256,
        'contents': resolved.decode(),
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
            'row': row + 1, 'time': float(residual_a[row, 0]),
            'values': [float(residual_a[row, index]),
                       float(residual_b[row, index])],
        }
        if residual[field]['max_abs'] > CPU_REPEAT_ABS:
            raise SystemExit(f'residual/{field}: CPU repeat '
                             f'{residual[field]["max_abs"]} > '
                             f'{CPU_REPEAT_ABS}')
    result['residual'] = {
        'sha256': [digest(args.run_a / 'residual.csv'),
                   digest(args.run_b / 'residual.csv')],
        'rows': 2000, 'fields': residual,
    }
    result['cpu_repeat_contract'] = {
        'basis': 'two observed mapped CPU2/OMP2 runs had zero field and residual differences',
        'absolute_tolerance': CPU_REPEAT_ABS,
        'relative_tolerance': 0.0,
        'raw_hdf5_byte_identity_required': False,
    }
    result['later_musa_contract'] = {
        'mapping': {'solution_group': 'soln',
                    'element_datasets': 'match by p<order>-<element-type>',
                    'fields': list(FIELDS),
                    'residual_columns': ['t', *FIELDS],
                    'residual_alignment': 'exact t at accepted steps 10..20000'},
        'field_upper_limit': 'abs <= 5e-11 + 5e-9*max(abs(CPU oracle))',
        'residual_upper_limit': 'abs <= 1e-10 + 1e-8*max(abs(CPU residual))',
        'missing_or_nonfinite': 'unconditional failure',
    }
    print(json.dumps(result, indent=2, sort_keys=True))


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='command', required=True)
    for command in ('identity', 'compare'):
        cmd = sub.add_parser(command)
        cmd.add_argument('source_msh', type=Path)
        cmd.add_argument('source_ini', type=Path)
        cmd.add_argument('mesh', type=Path)
        cmd.add_argument('config', type=Path)
        if command == 'compare':
            cmd.add_argument('run_a', type=Path)
            cmd.add_argument('run_b', type=Path)
    args = parser.parse_args()
    if args.command == 'identity':
        print(json.dumps(input_identity(args.source_msh, args.source_ini,
                                        args.mesh, args.config),
                         indent=2, sort_keys=True))
    else:
        compare(args)


if __name__ == '__main__':
    main()
