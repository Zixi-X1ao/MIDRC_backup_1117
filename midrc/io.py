import pathlib

import numpy as np


def dcm2nii(fdcm, fnii, reorient=False):
    import dicom2nifti
    dicom2nifti.dicom_series_to_nifti(fdcm, fnii, reorient_nifti=reorient)


def read_dcm(path):
    import pydicom
    path = pathlib.Path(path)
    if path.is_file():
        dicom = pydicom.dcmread(path)
        image = dicom.pixel_array
        spacing = np.array(dicom.get('PixelSpacing', (1,1)), dtype=float)
        position = dicom.ImagePositionPatient
        orientation = np.eye(3)
        orientation[:,0] = np.asarray(dicom.ImageOrientationPatient[:3])
        orientation[:,1] = np.asarray(dicom.ImageOrientationPatient[3:])
        orientation[:,2] = np.cross(orientation[:,0], orientation[:,1])
    else:
        dicoms = [pydicom.dcmread(x) for x in path.glob('*')]
        series = [x.SeriesNumber for x in dicoms]
        series = max(series, key=series.count)
        dicoms = [x for x in dicoms if x.SeriesNumber == series]
        positions = []
        orientations = []
        for dicom in dicoms:
            positions.append(np.asarray(dicom.ImagePositionPatient))
            orientation = np.eye(3)
            orientation[:,0] = np.asarray(dicom.ImageOrientationPatient[:3])
            orientation[:,1] = np.asarray(dicom.ImageOrientationPatient[3:])
            orientation[:,2] = np.cross(orientation[:,0], orientation[:,1])
            orientations.append(orientation)
        zpositions = [(y.T @ x)[2] for x, y in zip(positions, orientations, strict=True)]
        zspacings = [dicoms[0].get('SpacingBetweenSlices', 1)] if len(dicoms) == 1 else np.diff(sorted(zpositions))
        if np.std(zspacings) > 1e-4:
            raise ValueError('Non-uniform sampling or missing slices detected')
        dicoms = [x for _, x in sorted(zip(zpositions, dicoms, strict=True))]
        positions = [x for _, x in sorted(zip(zpositions, positions, strict=True))]
        orientations = [x for _, x in sorted(zip(zpositions, orientations, strict=True))]
        spacing = np.r_[dicoms[0].get('PixelSpacing', (1,1)), np.median(zspacings)]
        image = np.array([x.pixel_array for x in dicoms])
        position, orientation, dicom = positions[0], orientations[0], dicoms[0]
    image = image * dicom.get('RescaleSlope', 1) + dicom.get('RescaleIntercept', 0)
    return image, spacing, position, orientation, dicom


def read_nii(filepath):
    import nibabel as nib
    img = nib.load(filepath)
    image = np.transpose(img.dataobj[:], (2,1,0))
    spacing = np.linalg.norm(img.affine[:3,:3], axis=0)
    return image, spacing
