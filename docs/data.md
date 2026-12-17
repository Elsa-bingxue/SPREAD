# Study data

| Original record | Tissue | Use in SPREAD | Figure |
| --- | --- | --- | --- |
| [GSE233208](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233208) | 5xFAD and WT mouse brain | WT training, calibration, prediction and plaque analysis | 1–3, 5 |
| [GSE233208](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233208) | Human AD and control cortex | Age-matched comparison using conditional means | 5e |
| [GSE152506](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE152506) | AppNL-G-F study, WT sections | External transfer and myelination example | 1c, 3 |
| [GSE282203](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE282203) | APP23 study, WT sections | External transfer to naturally sparse sites | S3 |
| [GSE233983](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233983) | Young and aged mouse brain | Transfer across ages | S3 |
| [GSE298680](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE298680) | 6-OHDA mouse striatum | Transfer of the frozen RNA model | S3 |
| [GSE220442](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE220442) | Human middle temporal gyrus | Reference removal and restoration across donors | 4 |
| [Mendeley Data v1](https://data.mendeley.com/datasets/w7nw4km7xd/1) | Mouse PD, paired spatial RNA and MSI | Separate model for two ion intensities | 6 |

The links open the original study records. The mouse and human comparisons use different samples from the same GEO series. The two PD analyses use distinct datasets. Please cite the original studies when reusing their data.

The software includes programme gene definitions and generates synthetic examples locally. Study expression matrices, trained weights, individual predictions and processed folds are excluded. The archive records provide source data. The exact study splits, transformations and calibration inputs are additional analysis choices.

## Which record should I open?

- **WT prediction and disease comparison.** Start with [GSE233208](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233208). The reference was trained on WT mice in the 5xFAD study. The WT tests covered 38 mice. The disease analysis covered 42 mice. The human comparison in Fig. 5e used four matched donor pairs and the conditional mean only.
- **Transfer to another study.** The source fit and calibration were held fixed. The AppNL-G-F evaluation used six WT mice across ten sections. APP23, ageing and 6-OHDA analyses provide additional tests. A section is not necessarily an independent animal.
- **Human reference experiments.** The six donors in [GSE220442](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE220442) were used in a separate leave-one-donor-out experiment. This analysis asks what happens when the reference lacks measurements from a tissue compartment.
- **Paired RNA and mass spectrometry imaging.** [Vicari et al., Mendeley Data v1](https://doi.org/10.17632/w7nw4km7xd.1) provide the paired data described in [the original study](https://www.nature.com/articles/s41587-023-01937-y). The three-mouse analysis used mPD1, mPD3 and mPD4, held out one mouse at a time. The targets were the intensities of two ions associated with dopamine and 3-MT.

## Preparing a new dataset

Use the [input guide](input_format.md) to prepare per-section neighbourhoods and separate reference, calibration and query groups. The [WT evaluation guide](../reproduction/README.md) describes the arrays used to check the five original study folds. No command downloads a study automatically.
