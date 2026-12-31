from __future__ import print_function

import argparse
import codecs
from contextlib import contextmanager
import sys
import io
from opencc import OpenCC


@contextmanager
def _open_stream(path, mode, encoding, stream):
    if path:
        with io.open(path, mode, encoding=encoding) as f:
            yield f
    elif hasattr(stream, 'buffer'):
        # Keep any decoded input and pending output on the original wrapper.
        if codecs.lookup(stream.encoding).name == codecs.lookup(encoding).name:
            yield stream
            return
        if mode == 'w':
            stream.flush()
        # Apply the requested encoding without taking ownership of stdio.
        wrapper = io.TextIOWrapper(stream.buffer, encoding=encoding)
        try:
            yield wrapper
        finally:
            wrapper.detach()
    elif sys.version_info[0] == 2 and not isinstance(stream, io.TextIOBase):
        codec = codecs.getreader if mode == 'r' else codecs.getwriter
        yield codec(encoding)(stream)
    else:
        # Redirected text streams such as StringIO already handle Unicode.
        yield stream


def main():
    parser = argparse.ArgumentParser(
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument('-i', '--input', metavar='<file>',
                        help='Read original text from <file>.')
    parser.add_argument('-o', '--output', metavar='<file>',
                        help='Write converted text to <file>.')
    parser.add_argument('-c', '--config', metavar='<conversion>',
                        help='Conversion')
    parser.add_argument('--in-enc', metavar='<encoding>', default='UTF-8',
                        help='Encoding for input')
    parser.add_argument('--out-enc', metavar='<encoding>', default='UTF-8',
                        help='Encoding for output')
    args = parser.parse_args()

    if args.config is None:
        print("Please specify a conversion.", file=sys.stderr)
        return 1

    cc = OpenCC(args.config)

    with _open_stream(args.input, 'r', args.in_enc, sys.stdin) as f:
        input_str = f.read()
    output_str = cc.convert(input_str)
    with _open_stream(args.output, 'w', args.out_enc, sys.stdout) as f:
        f.write(output_str)

    return 0


if __name__ == '__main__':
    sys.exit(main())
