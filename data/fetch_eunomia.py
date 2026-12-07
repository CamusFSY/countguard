"""Fetch the three synthetic OMOP tables used by the CountGuard demo."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile

RELEASE = '3d349dcdd79cc346b8e36eb837e49feffe7f7497'
URL = f'https://raw.githubusercontent.com/OHDSI/EunomiaDatasets/{RELEASE}/datasets/GiBleed/GiBleed_5.3.zip'
DIGEST = '081b82e84c90e2904e02c26546e46412b01cce566071c77e0c4a355c2d0612f9'
TABLES = ('PERSON.csv', 'CONDITION_OCCURRENCE.csv', 'CONCEPT.csv')


def fetch():
    target = Path(__file__).resolve().parent / 'raw' / 'GiBleed_5.3'
    target.parent.mkdir(parents=True, exist_ok=True)
    with urlopen(URL, timeout=90) as response:
        archive = response.read()
    if sha256(archive).hexdigest() != DIGEST:
        raise ValueError('The archive checksum differs from the published artifact input.')
    with ZipFile(BytesIO(archive)) as source, TemporaryDirectory(dir=target.parent) as temporary:
        staging = Path(temporary)
        for name in TABLES:
            (staging / name).write_bytes(source.read(f'GiBleed_5.3/{name}'))
        target.mkdir(exist_ok=True)
        for name in TABLES:
            (staging / name).replace(target / name)
    print(f'Synthetic tables ready in {target}.')


if __name__ == '__main__':
    fetch()
