
def features(image, mask, spacing):
    import radiomics
    import SimpleITK as sitk  # noqa: N813
    radiomics.logger.setLevel(radiomics.logging.ERROR)
    extractor = radiomics.featureextractor.RadiomicsFeatureExtractor()
    extractor.enableAllFeatures()
    extractor.settings['resampledPixelSpacing'] = None
    simage = sitk.GetImageFromArray(image)
    simage.SetSpacing(spacing)
    smask = sitk.GetImageFromArray(mask)
    smask.SetSpacing(spacing)
    return dict(extractor.execute(simage, smask))
