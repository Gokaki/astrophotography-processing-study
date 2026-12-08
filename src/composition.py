"""Portable composition equations extracted from the retained processing trials.

Inputs are prepared nonlinear RGB displays with channel-first shape (3, H, W).
The native preprocessing steps are described in docs/processing.md.
"""

from pathlib import Path
import argparse
import json
import math
import numpy as np


def _rgb(*arrays):
    converted = [np.asarray(array, dtype=np.float64) for array in arrays]
    shape = converted[0].shape
    if len(shape) != 3 or shape[0] != 3 or min(shape[1:]) == 0:
        raise ValueError("Expected RGB arrays of shape (3, height, width)")
    if any(array.shape != shape for array in converted):
        raise ValueError("RGB arrays must have matching shapes")
    if any(not np.isfinite(array).all() for array in converted):
        raise ValueError("RGB arrays must contain finite samples")
    return converted


def screen_recompose(base, reference, replacement, epsilon=1e-7):
    """Keep the recorded RGB screen factor while replacing a starless display.

    Pixels with a saturated reference channel keep the original base in all
    channels. Values outside 0..1 are retained for subsequent inspection.
    """
    base, reference, replacement = _rgb(base, reference, replacement)
    if not math.isfinite(epsilon) or not 0 < epsilon < 1:
        raise ValueError("epsilon must be finite and between zero and one")
    valid = np.min(1 - reference, axis=0) > epsilon
    factor = np.zeros_like(base)
    np.divide(1 - base, 1 - reference, out=factor, where=valid[None, :, :])
    result = base + (replacement - reference) * factor
    return result, int((~valid).sum())


def transfer_tone(base, large_scale_difference, gain=1.0):
    """Transfer an already filtered RGB tone difference with one common gain."""
    base, difference = _rgb(base, large_scale_difference)
    if not math.isfinite(gain) or gain <= 0:
        raise ValueError("gain must be finite and positive")
    return gain * (base + difference)


def bounded_opacity(baseline, proposal):
    """Find a shared RGB opacity within the baseline's available 0..1 range."""
    baseline, proposal = _rgb(baseline, proposal)
    if baseline.min() < 0 or baseline.max() > 1:
        raise ValueError("The baseline must be within 0..1")
    delta = proposal - baseline
    upper = np.full_like(delta, np.inf)
    lower = np.full_like(delta, np.inf)
    np.divide(1 - baseline, delta, out=upper, where=delta > 0)
    np.divide(-baseline, delta, out=lower, where=delta < 0)
    alpha = np.clip(np.minimum(upper, lower).min(axis=0), 0, 1).astype(np.float32)
    return np.nextafter(alpha, np.zeros_like(alpha))


REQUIRED_ARRAYS = {'screen': ('base', 'reference', 'replacement'), 'tone': ('base', 'difference')}


def inspect_archive(path, operation, memory_limit_mib=512):
    """Read NPY member headers before allocating the prepared display arrays."""
    import zipfile
    if not math.isfinite(memory_limit_mib) or memory_limit_mib <= 0:
        raise ValueError('Memory limit must be a finite positive number of MiB')
    rows = []
    with zipfile.ZipFile(path) as archive:
        members = archive.infolist()
        names = [member.filename for member in members]
        if len(names) != len(set(names)):
            raise ValueError('NPZ has duplicate members; save each required array once')
        missing = [key for key in REQUIRED_ARRAYS[operation] if key+'.npy' not in names]
        if missing:
            raise ValueError('Missing arrays: '+', '.join(missing)+'. '+operation+' requires '+', '.join(REQUIRED_ARRAYS[operation])+'. Use the sample command for a small starting input.')
        for key in REQUIRED_ARRAYS[operation]:
            member = archive.getinfo(key+'.npy')
            with archive.open(member) as stream:
                version = np.lib.format.read_magic(stream)
                if version == (1, 0):
                    shape, order, dtype = np.lib.format.read_array_header_1_0(stream)
                elif version == (2, 0):
                    shape, order, dtype = np.lib.format.read_array_header_2_0(stream)
                else:
                    raise ValueError(key+': save a plain floating NPY version 1 or 2 member')
                if dtype.kind != 'f' or dtype.itemsize not in (2, 4, 8):
                    raise ValueError(key+': expected floating-point RGB (float16, float32 or float64). Prepare the display arrays before composing.')
                if len(shape) != 3 or shape[0] != 3 or any(size <= 0 for size in shape):
                    raise ValueError(key+': expected channel-first RGB shape (3, height, width); got '+str(shape))
                size = math.prod(shape)*dtype.itemsize
                if stream.tell()+size != member.file_size:
                    raise ValueError(key+': NPY header and stored payload length disagree')
                rows.append({'name': key, 'shape': list(shape), 'dtype': str(dtype),
                             'array_bytes': size, 'fortran_order': order})
        if any(row['shape'] != rows[0]['shape'] for row in rows):
            raise ValueError('Required RGB arrays have different shapes: '+', '.join(row['name']+'='+str(row['shape']) for row in rows))
    samples = math.prod(rows[0]['shape'])
    # Full-array float64 equations, input buffers, temporaries and fixed overhead.
    estimated = 64*1024**2+sum(row['array_bytes'] for row in rows)+samples*8*(12 if operation == 'screen' else 6)
    if estimated > memory_limit_mib*1024**2:
        raise ValueError('Estimated working memory is '+format(estimated/1024**2, '.1f')+' MiB for '+str(rows[0]['shape'])+
                         ', above --memory-limit-mib '+str(memory_limit_mib)+'. Use a smaller prepared crop or choose a budget that fits available RAM.')
    return {'arrays': rows, 'estimated_working_bytes': estimated,
            'memory_limit_mib': memory_limit_mib,
            'estimate_basis': 'Full-array input and float64 temporary buffers plus 64 MiB overhead; estimate, not a process memory cap.'}


def sample_input(operation):
    """A small deterministic display example; no observed astronomical data."""
    y, x = np.mgrid[0:32, 0:48]
    ramp = .1+.35*x/47+.1*y/31
    base = np.stack([ramp, .9*ramp, .8*ramp]).astype(np.float32)
    if operation == 'tone':
        difference = np.stack([.02*np.cos(x/10), .01*np.cos(x/10), .015*np.cos(x/10)]).astype(np.float32)
        return {'base': base, 'difference': difference}
    reference = base*.7
    replacement = reference+.025*np.exp(-((x-24)**2+(y-16)**2)/100)[None, :, :]
    return {'base': base, 'reference': reference, 'replacement': replacement.astype(np.float32)}


def main(argv=None):
    import hashlib
    import shutil
    import zipfile
    parser = argparse.ArgumentParser(description='Compose prepared local RGB displays or generate a small synthetic input.', allow_abbrev=False)
    commands = parser.add_subparsers(dest='operation', required=True)
    sample = commands.add_parser('sample', help='Create a small synthetic starting NPZ')
    sample.add_argument('for_operation', choices=sorted(REQUIRED_ARRAYS))
    sample.add_argument('output', type=Path, help='New NPZ input path')
    for operation in ('screen', 'tone'):
        command = commands.add_parser(operation, help='Replace a starless display' if operation == 'screen' else 'Apply a prepared broad tone difference')
        command.add_argument('input', type=Path, help='NPZ with '+', '.join(REQUIRED_ARRAYS[operation])+'; each array is (3, height, width) floating data')
        command.add_argument('output', type=Path, nargs='?', help='New result NPZ path; omit with --check-only')
        command.add_argument('--check-only', action='store_true', help='Check keys, shape, finite samples and resource estimate before choosing an output')
        command.add_argument('--memory-limit-mib', type=float, default=512, help='Preflight working-memory budget in MiB (default: 512); processing is sequential NumPy')
        if operation == 'tone':
            command.add_argument('--gain', type=float, default=1.0, help='Positive common RGB gain applied after adding the prepared difference (default: 1)')
        else:
            command.add_argument('--epsilon', type=float, default=1e-7, help='Keep base pixels where any reference denominator is at most this value (default: 1e-7)')
    args = parser.parse_args(argv)
    try:
        if args.output is not None and args.output.exists():
            raise ValueError('Output already exists. Choose a new path.')
        if args.operation == 'sample':
            arrays = sample_input(args.for_operation)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open('xb') as stream:
                np.savez_compressed(stream, **arrays, description='Synthetic prepared RGB display example')
            print(json.dumps({'synthetic': True, 'for_operation': args.for_operation,
                              'keys': list(arrays), 'shape': [3, 32, 48], 'output': str(args.output.resolve())}, indent=2))
            return 0
        if args.check_only and args.output is not None:
            raise ValueError('Omit the output path with --check-only; the check saves no result')
        if not args.check_only and args.output is None:
            raise ValueError('Choose a new output NPZ path, or use --check-only to review the input first')
        if args.operation == 'tone' and (not math.isfinite(args.gain) or args.gain <= 0):
            raise ValueError('--gain must be finite and positive')
        if args.operation == 'screen' and (not math.isfinite(args.epsilon) or not 0 < args.epsilon < 1):
            raise ValueError('--epsilon must be finite and between zero and one')
        report = inspect_archive(args.input, args.operation, args.memory_limit_mib)
        warnings = []
        arrays = {}
        with np.load(args.input, allow_pickle=False) as inputs:
            for row in report['arrays']:
                key = row['name'];array = inputs[key]
                if not np.isfinite(array).all():
                    raise ValueError(key+': nonfinite samples found. Prepare a finite aligned display array before composition.')
                row.update(minimum=float(array.min()), maximum=float(array.max()),
                           below_zero=int((array < 0).sum()), above_one=int((array > 1).sum()))
                if row['below_zero'] or row['above_one']:
                    warnings.append(key+' contains values outside 0..1; numerical output retains those values.')
                arrays[key] = array
        parameters = {'gain': args.gain} if args.operation == 'tone' else {'epsilon': args.epsilon}
        report.update(operation=args.operation, parameters=parameters, warnings=warnings,
                      alignment_requirement='Prepare arrays on the same pixel grid before using this command.',
                      check_only=args.check_only)
        if args.check_only:
            print(json.dumps(report, indent=2, allow_nan=False))
            return 0
        parent = args.output.parent.resolve()
        while not parent.exists():
            parent = parent.parent
        required_disk = math.prod(report['arrays'][0]['shape'])*8+1024**2
        if shutil.disk_usage(parent).free < required_disk:
            raise ValueError('Not enough free output space for the float64 result and NPZ overhead; choose a different output location')
        if args.operation == 'screen':
            result, guarded = screen_recompose(arrays['base'], arrays['reference'], arrays['replacement'], args.epsilon)
        else:
            result = transfer_tone(arrays['base'], arrays['difference'], args.gain)
            guarded = 0
        if not np.isfinite(result).all():
            raise ValueError('Composition produced nonfinite values. Reduce the gain or inspect the prepared input ranges.')
        digest = hashlib.sha256()
        with args.input.open('rb') as stream:
            for block in iter(lambda: stream.read(1024*1024), b''):
                digest.update(block)
        report.update(shape=list(result.shape), minimum=float(result.min()), maximum=float(result.max()),
                      below_zero=int((result < 0).sum()), above_one=int((result > 1).sum()),
                      guarded_reference_pixels=guarded, input_sha256=digest.hexdigest())
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open('xb') as output:
            np.savez_compressed(output, image=result, report=json.dumps(report, allow_nan=False))
        print(json.dumps(dict(report, output=str(args.output.resolve())), indent=2, allow_nan=False))
        return 0
    except (OSError, ValueError, KeyError, EOFError, zipfile.BadZipFile, RuntimeError, MemoryError) as exc:
        parser.exit(2, 'Composition error: '+str(exc)+'\n')


if __name__ == '__main__':
    raise SystemExit(main())
