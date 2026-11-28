import argparse
import json
import os
from pathlib import Path
import re
import subprocess

PACKAGE = Path('Packages/com.coolishbee.apple-signin')
VERSION = re.compile(r'(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-((?:0|[1-9][0-9]*|[0-9]*[A-Za-z-][0-9A-Za-z-]*)(?:\.(?:0|[1-9][0-9]*|[0-9]*[A-Za-z-][0-9A-Za-z-]*))*))?')


def valid_version(value):
    if not isinstance(value, str) or not VERSION.fullmatch(value):
        raise ValueError('A valid version is required. Build metadata is not supported.')
    return value


def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()


def validate():
    manifest = json.loads((PACKAGE / 'package.json').read_text())
    assert manifest['name'] == 'com.coolishbee.apple-signin'
    valid_version(manifest['version'])
    assert manifest['license'] == 'MIT'
    assert 'com.unity.test-framework' not in manifest['dependencies']
    for relative in ['README.md', 'README.md.meta', 'LICENSE', 'LICENSE.meta', 'CHANGELOG.md']:
        assert (PACKAGE / relative).is_file(), relative
    assert Path('LICENSE').read_bytes() == (PACKAGE / 'LICENSE').read_bytes(), 'License files differ.'
    for sample in manifest['samples']:
        assert (PACKAGE / sample['path']).is_dir(), sample['path']
    packed = json.loads(subprocess.check_output(
        ['npm', 'pack', '--dry-run', '--json', '--ignore-scripts'], cwd=PACKAGE, text=True))[0]
    names = {item['path'] for item in packed['files']}
    assert {'README.md', 'LICENSE', 'package.json', 'CHANGELOG.md'} <= names
    for prefix in ['Runtime/', 'Editor/', 'Runtime/Plugins/', 'Samples~/']:
        assert any(name.startswith(prefix) for name in names), prefix
    assert not any(name.startswith(('SampleProject/', '.github/')) for name in names)
    assert packed['size'] < 512 * 1024 * 1024
    for asset in PACKAGE.rglob('*'):
        if asset.is_file() and not asset.name.endswith('.meta'):
            assert asset.with_name(asset.name + '.meta').is_file(), str(asset)
    sample = PACKAGE / 'Samples~/SignInSample'
    project_sample = Path('SampleProject/Assets/SignInSample')
    sample_files = {path.relative_to(sample) for path in sample.rglob('*')
                    if path.is_file() and path.suffix != '.meta'}
    project_files = {path.relative_to(project_sample) for path in project_sample.rglob('*')
                     if path.is_file() and path.suffix != '.meta'}
    assert sample_files == project_files, 'Sample file lists differ.'
    for relative in sample_files:
        assert (sample / relative).read_bytes() == (project_sample / relative).read_bytes(), str(relative)
    candidates = subprocess.check_output(
        ['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard'])
    for name in set(candidates.decode().split('\0')) - {''}:
        path = Path(name)
        if path.is_file():
            content = path.read_bytes()
            if b'\0' not in content:
                try:
                    text = content.decode('utf-8')
                except UnicodeDecodeError:
                    continue
                assert not re.search(r'[\uac00-\ud7a3]', text), \
                    f'Use English for repository text: {name}'
    print('Package metadata and distribution files validated.')


def decide(retry_version=None):
    manifest = json.loads((PACKAGE / 'package.json').read_text())
    version = valid_version(retry_version or manifest['version'])
    tag = 'v' + version
    exists = subprocess.run(['git', 'show-ref', '--verify', '--quiet', 'refs/tags/' + tag]).returncode == 0
    if retry_version and not exists:
        raise ValueError('The requested retry tag does not exist.')
    if exists:
        tagged = json.loads(git('show', f'{tag}:{PACKAGE}/package.json'))
        assert tagged['name'] == manifest['name'] and tagged['version'] == version
        subprocess.run(['git', 'merge-base', '--is-ancestor', tag, 'HEAD'], check=True)
    values = {'version': version, 'tag': tag, 'create': str(not exists).lower(),
              'publish': str(bool(retry_version) or not exists).lower()}
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a') as stream:
            for key, value in values.items():
                stream.write(f'{key}={value}\n')
    print(json.dumps(values))
    return values


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['validate', 'decide'])
    parser.add_argument('--retry-version', default='')
    args = parser.parse_args()
    if args.command == 'validate':
        validate()
    else:
        decide(args.retry_version)
