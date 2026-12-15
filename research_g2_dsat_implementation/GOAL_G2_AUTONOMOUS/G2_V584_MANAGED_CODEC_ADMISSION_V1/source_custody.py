"""Manager-side source custody functions embedded in the derived manager."""


def codec_authority(plan):
    runtime = plan['runtime_sources']
    names = [os.path.normcase(row['path']) for row in runtime]
    require(len(names) == len(set(names)) == plan['runtime_source_count'], 'MANAGEMENT_SOURCE_SET_SHAPE')
    encodings = PYTHON.parent / 'Lib' / 'encodings'
    expected = {os.path.normcase(str(encodings / 'utf_16_le.py')),
                os.path.normcase(str(encodings / '__pycache__' / 'utf_16_le.cpython-314.pyc'))}
    guards = {os.path.normcase(row['path']): row for row in plan['command_codec_objects']}
    require(len(plan['command_codec_objects']) == len(guards) == 2 and set(guards) == expected,
            'MANAGEMENT_CODEC_AUTHORITY_SET')
    by_path = dict(zip(names, runtime, strict=True))
    for path, authority in guards.items():
        source = by_path.get(path)
        require(source is not None and all(source[key] == authority[key] for key in ('identity', 'bytes', 'sha256')),
                'MANAGEMENT_CODEC_RUNTIME_JOIN')
        require(authority['owner'] in SD_OWNERS and not authority['ordinary_maximum'] & 0xD0156,
                'MANAGEMENT_CODEC_EXPECTED_AUTHORITY')
    return guards


def require_codec_descriptor(handle, expected, ordinary):
    descriptor = api.descriptor(handle)
    maximum = api.allowed_mask(descriptor['raw'], ordinary)
    require(descriptor['sha256'] == expected['descriptor_sha256'] and descriptor['owner'] == expected['owner']
            and maximum == expected['ordinary_maximum'] and not maximum & 0xD0156,
            'MANAGEMENT_CODEC_ACTUAL_AUTHORITY')


def pin_runtime_sources(held, ordinary, plan):
    codec_guards = codec_authority(plan)
    source_rows = []
    parents = {}
    codec_rows = []
    for parent in DIRECTORY.parents:
        canonical = os.path.normcase(str(parent))
        handle = held.enter_context(api.open(parent, 0x120081, directory=True, share=3))
        parents[canonical] = (handle, parent, api.identity(handle, parent, directory=True))
    for source in plan['runtime_sources']:
        path = Path(source['path'])
        codec = codec_guards.get(os.path.normcase(str(path)))
        handle, identity = pin_source(held, source, require_unique_link=codec is not None)
        source_rows.append((handle, identity))
        if codec is not None:
            require_codec_descriptor(handle, codec, ordinary)
            codec_rows.append((handle, codec))
        for parent in path.parents:
            canonical = os.path.normcase(str(parent))
            if canonical in parents:
                continue
            parent_handle = held.enter_context(api.open(parent, 0x120081, directory=True, share=3))
            parents[canonical] = (parent_handle, parent, api.identity(parent_handle, parent, directory=True))
            descriptor = api.descriptor(parent_handle)
            maximum = api.allowed_mask(descriptor['raw'], ordinary)
            if canonical.startswith(('c:\\windows', 'c:\\program files', 'd:\\g2-cc02-formalhostcode-v1')):
                require(descriptor['owner'] in SD_OWNERS and not maximum & 0xD0156,
                        'MANAGEMENT_RUNTIME_DIRECTORY_AUTHORITY')
    require(len(source_rows) == plan['runtime_source_count'] and len(codec_rows) == 2, 'MANAGEMENT_FULL_SOURCE_SET')
    return source_rows, list(parents.values()), codec_rows


def recheck_runtime_sources(source_rows, parent_rows, codec_rows, ordinary):
    recheck(source_rows, parent_rows)
    for handle, authority in codec_rows:
        require_codec_descriptor(handle, authority, ordinary)
