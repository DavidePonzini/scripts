#!/usr/bin/env python
"""Pull every locally tagged Docker image without changing existing containers."""

import re
import subprocess
import sys

from dav_tools import argument_parser, messages


def pull_images(show_compose: bool = False) -> int:
    listing = subprocess.run(
        ['docker', 'image', 'ls', '--format', '{{.Repository}}:{{.Tag}}'],
        stdout=subprocess.PIPE, text=True, check=True,
    )
    images = sorted({
        ref for ref in listing.stdout.splitlines() if ref and '<none>' not in ref
    })
    if not images and not show_compose:
        messages.info('No tagged images found.')
        return 0

    lines = ['services:' if images else 'services: {}']
    for index, image in enumerate(images):
        name = re.sub(r'[^a-z0-9_-]+', '-', image.lower())
        lines.append(f'  {index}-{name}:')
        lines.append(f'    image: "{image}"')

    config = '\n'.join(lines) + '\n'
    if show_compose:
        sys.stdout.write(config)
        return 0

    result = subprocess.run(
        ['docker', 'compose', '-p', 'docker-pull', '-f', '-',
         'pull', '--policy', 'always', '--ignore-pull-failures'],
        input=config, text=True, check=True,
    )
    return result.returncode


def main() -> int:
    argument_parser.set_description(__doc__)
    argument_parser.add_argument(
        '--show-compose', action='store_true',
        help='Write the generated Compose YAML to stdout and exit without pulling.',
    )
    args = argument_parser.args
    return pull_images(args.show_compose)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        messages.warning('Interrupted')
        sys.exit(130)
    except (OSError, subprocess.CalledProcessError) as error:
        messages.error(str(error))
        sys.exit(1)
