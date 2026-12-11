"""Restore a competition submission from its files in this repository."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parent
BUFFER = 1 << 20


def join_parts(parts, destination):
    with destination.open('wb') as output:
        for name in parts:
            with (ROOT / name).open('rb') as part:
                shutil.copyfileobj(part, output, BUFFER)


def copy_checked(source, destination, expected):
    sha = hashlib.sha256()
    for block in iter(lambda: source.read(BUFFER), b''):
        sha.update(block)
        destination.write(block)
    if sha.hexdigest() != expected:
        raise ValueError('A circuit member does not match its recorded SHA-256')


def restore_older(record, newest, work, output):
    base = work / 'latest.zip'
    join_parts(newest['parts'], base)
    member_zip = work / 'member.zip'
    with ZipFile(base) as root, ZipFile(output, 'w', ZIP_DEFLATED, compresslevel=6) as submission:
        for name, entry in record['members'].items():
            with submission.open(name, 'w', force_zip64=True) as dest:
                if shared := entry.get('trium_bt_member'):
                    with root.open(shared) as reader:
                        copy_checked(reader, dest, entry['sha256'])
                else:
                    join_parts(entry['parts'], member_zip)
                    with ZipFile(member_zip) as member, member.open('data') as reader:
                        copy_checked(reader, dest, entry['sha256'])


def restore(catalog, key, destination):
    record = catalog[key]
    destination.mkdir(parents=True, exist_ok=True)
    output = destination / f'{key}.zip'
    receipt_file = output.with_suffix('.json')
    if output.exists() or (record.get('receipt') and receipt_file.exists()):
        raise FileExistsError(f'Choose a new output directory for {key}')
    with tempfile.TemporaryDirectory(dir=destination) as temp:
        work = Path(temp)
        ready = work / 'ready.zip'
        if 'parts' in record:
            join_parts(record['parts'], ready)
        else:
            restore_older(record, catalog['trium-bt'], work, ready)
        with ready.open('rb') as handle:
            actual_hash = hashlib.file_digest(handle, 'sha256').hexdigest()
        if 'parts' in record and record['source_archive_sha256'] != actual_hash:
            raise ValueError('The restored submission does not match its recorded SHA-256')
        ready.replace(output)
        if path := record.get('receipt'):
            receipt = json.loads((ROOT / path).read_bytes())
            receipt['source_archive_sha256'] = receipt['archive_sha256']
            receipt['archive_sha256'] = actual_hash
            receipt_file.write_text(json.dumps(receipt, indent=2) + '\n')
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('solution', nargs='?')
    parser.add_argument('--list', action='store_true')
    parser.add_argument('--output-dir', type=Path, default=Path.cwd() / 'restored')
    args = parser.parse_args()
    catalog = json.loads((ROOT / 'solutions.json').read_bytes())
    if args.list:
        for name, data in catalog.items():
            score = data.get('improvement')
            suffix = f'  {score:.5f}×' if score is not None else ''
            print(f'{name:23}{suffix}')
    elif args.solution not in catalog:
        parser.error('Select a solution from --list')
    else:
        print(restore(catalog, args.solution, args.output_dir))
