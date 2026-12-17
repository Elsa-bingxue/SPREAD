# Study data

| Original record | Tissue | Use in SPREAD | Figure |
| --- | --- | --- | --- |
| [GSE233208](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233208) | 5xFAD and WT mouse brain | WT training, calibration, prediction and plaque analysis | 1–3, 5 |
| [GSE233208](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233208) | Human AD and control cortex | Age-matched comparison using conditional means | 5e |
| [GSE152506](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE152506) | AppNL-G-F study, WT sections | External transfer and myelination example | 1a,c, 3 |
| [GSE282203](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE282203) | APP23 study, WT sections | External transfer to naturally sparse sites | 1a, S3 |
| [GSE233983](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233983) | Young and aged mouse brain | Transfer across ages | 1a, S3 |
| [GSE298680](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE298680) | PD study, 24 striatal sections | Predict programme activity with the fixed WT model | 1a, S3 |
| [GSE220442](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE220442) | Human middle temporal gyrus | Reference removal and restoration across donors | 4 |
| [Mendeley Data v1](https://data.mendeley.com/datasets/w7nw4km7xd/1) | PD study, paired RNA and MSI in three mice | Fit on two mice and predict two ion intensities in the third | 1a, 6 |

## Reference and test samples

The 5xFAD study contributed 38 wild-type mice for reference fitting, calibration
and held-out testing, and 42 5xFAD mice for the disease analysis. The human
comparison in Fig. 5e used four age-matched donor pairs from the same GEO series
and the conditional mean alone.

For the four RNA transfer studies, we fixed the reference and calibration
from the first training fold. The AppNL-G-F analysis included ten sections
from six WT mice.

### Parkinson’s disease (PD) and RNA transfer

The 6-OHDA study (GSE298680) contributed 12 control and 12 mild-lesion
striatal sections. Each section contributed 128 sites, for a total of
3,072. We applied the WT model without refitting it.

## Reference omission

The human middle temporal gyrus analysis used six donors from GSE220442.
Each fit held out one donor. Removing all training labels in a specified tissue
compartment was compared with removing the same number of labels at random.

## Paired RNA and mass spectrometry imaging in a separate PD cohort

[Vicari et al.](https://www.nature.com/articles/s41587-023-01937-y) deposited the paired
sections in [Mendeley Data](https://doi.org/10.17632/w7nw4km7xd.1). Each fit held out one
of three mice (mPD1, mPD3 or mPD4) and predicted two ion intensities associated
with dopamine and 3-methoxytyramine (3-MT). The three mice had unilateral
6-OHDA lesions and contributed 2,206, 2,526 and 2,379 paired sites,
respectively. We fitted this model separately from the RNA transfer analysis.

## Data access

The original repositories specify the terms of reuse. Cite the source studies
for any data used. The package provides gene definitions and simulated examples.
The [input guide](input_format.md) covers new sections. The
[WT evaluation](../reproduction/README.md) describes the additional processed arrays
needed to repeat the five-fold analysis.
