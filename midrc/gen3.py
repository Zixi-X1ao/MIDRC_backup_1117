import pathlib
import shutil
import tempfile

import pandas as pd
import pydicom
from gen3.auth import Gen3Auth
from gen3.query import Gen3Query
from gen3.tools.download.drs_download import Downloadable, DownloadManager


class Gen3:

    def __init__(self, credentials):
        shutil.rmtree(pathlib.Path('~/.cache/gen3').expanduser(), ignore_errors=True)
        self.credentials = pathlib.Path(credentials)
        self.auth = Gen3Auth('https://data.midrc.org', refresh_file=str(credentials))

    def download(self, object_id, save_directory=None, exist_skip=False, return_directory=True, quiet=True):
        if save_directory is None:
            save_directory = pathlib.Path(tempfile.gettempdir()) / 'gen3_downloads'
        else:
            save_directory = pathlib.Path(save_directory)
        downloads = [Downloadable(object_id, hostname='data.midrc.org')]
        manager = DownloadManager('data.midrc.org', self.auth, downloads, show_progress=not quiet)
        directory = (save_directory / manager.download_list[0].file_name).with_suffix('')
        if not directory.is_dir() or exist_skip:
            statuses = manager.download(downloads, save_directory=save_directory, delete_unpacked_packages=True, show_progress=not quiet)
            if statuses[object_id].status.lower() != 'downloaded':
                raise RuntimeError(f'Failed to download "{object_id}"')
        return directory

    def drs_pull(self, object_id, save_directory=None):
        if save_directory is None:
            save_directory = pathlib.Path(tempfile.gettempdir()) / 'gen3_downloads'
        output = subprocess.run(f'gen3 --auth "{self.credentials}" --endpoint data.midrc.org drs-pull object "{object_id}" --output-dir "{save_directory}"', capture_output=True, shell=True)
        stdout = output.stdout.decode()
        result = json.loads(stdout.splitlines()[-1])
        if result['failed']:
            raise RuntimeError(stdout)
        # directory = save_directory / case_id / study_uid / series_uid
        directory = save_directory
        return directory

    def query(self, filters=None):
        if filters is None:
            filters = {
                'AND': [
                    {'=': {'data_category': 'CT'}},
                    {'=': {'data_type': 'DICOM'}},
                    {'=': {'loinc_system': 'Chest'}},
                ]}
        query = Gen3Query(self.auth)
        return pd.DataFrame(query.raw_data_download(
            data_type='data_file',
            fields=None,
            filter_object=filters))
