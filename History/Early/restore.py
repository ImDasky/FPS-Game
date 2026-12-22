"""Check this handoff, or reproduce the saved files exactly. Python 3.11+, standard library."""
from pathlib import Path, PurePosixPath
import argparse, hashlib, json, sys
ROOT=Path(__file__).resolve().parent
def require(test, message):
    if not test:
        raise ValueError(message)
def local(key):
    path=PurePosixPath(key)
    require(not path.is_absolute() and '..' not in path.parts and '\\' not in key, f'Unsafe path {key}')
    file=ROOT.joinpath(*path.parts)
    require(file.resolve().is_relative_to(ROOT) and file.is_file(), f'Absent or invalid file {key}')
    return file
def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()
def verify():
    hashes={}
    for row in local('SHA256SUMS').read_text('utf-8').splitlines():
        expected, name = row.split('  ',1)
        require(name not in hashes and digest(local(name))==expected, f'Checksum failure in {name}')
        hashes[name]=expected
    members=json.loads(local('History/Members.json').read_text('utf-8'))
    total=0
    for archive, records in members.items():
        for name, obj in records.items():
            require(hashes.get(obj['path'])==obj['sha256'],f'Bad archived member {archive} -> {name}')
            total+=1
    print(f'Passed {len(hashes)} file checks and {total} original ZIP member checks.')
def chunks(record, shared):
    for part in record.get('parts') or [record['path']]:
        if isinstance(part,str):
            with local(part).open('rb') as stream:
                while block:=stream.read(1024*1024):
                    yield block
        else:
            offset,size=part
            require(offset>=0 and size>0, 'Invalid segment')
            shared.seek(offset)
            block=shared.read(size)
            require(len(block)==size,'Incomplete ZipData.bin')
            yield block
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,help='Create this NEW directory and write exact original files. Default is check only.')
    p.add_argument('--only',nargs='+',metavar='FILENAME',help='Choose original filenames from History/INDEX.md')
    args=p.parse_args()
    records=json.loads(local('History/Originals.json').read_text('utf-8'))
    names=args.only or list(records)
    for name in names:
        require(name in records and Path(name).name==name and '/' not in name and '\\' not in name and ':' not in name and name not in ('.','..'),f'Unknown file {name}')
    require(len(names)==len(set(names)), 'Duplicate selection')
    verify()
    if args.output:
        args.output.mkdir(exist_ok=False)
    with local('History/ZipData.bin').open('rb') as shared:
        for name in names:
            record=records[name]
            sha=hashlib.sha256()
            size=0
            stream=(args.output/name).open('xb') if args.output else None
            try:
                for block in chunks(record,shared):
                    sha.update(block)
                    size+=len(block)
                    if stream is not None: stream.write(block)
            finally:
                if stream is not None: stream.close()
            require(sha.hexdigest()==record['sha256'] and size==record['bytes'], f'Corrupt original {name}')
            print(f'OK  {name}')
    print('Verified',len(names),'original files.', 'Saved to '+str(args.output) if args.output else 'No files written.')
if __name__=='__main__':
    try:
        main()
    except (OSError, KeyError, ValueError) as ex:
        sys.exit(f'Stopped: {ex}')
