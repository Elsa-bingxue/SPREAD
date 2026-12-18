# Study data

| Data | Tissue | Analysis | Figures |
| --- | --- | --- | --- |
| [GSE233208](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233208) | 5xFAD study | 38 WT mice for reference fitting and evaluation, 42 5xFAD mice for disease analyses | 1–3, 5, 6, S1–S2, S5 |
| [GSE233208](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233208) | Human AD and control cortex | Four matched donor pairs. Human conditional means only | 5e |
| [GSE152506](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE152506) | AppNL-G-F study | Six WT mice for transfer. Six disease mice for plaque-index and age comparisons with WT | 1, 3, 6, S2–S3, S5 |
| [GSE282203](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE282203) | APP23 study | 33 WT mice for transfer. 32 disease and 33 WT mice for regional contrasts | 1, 6, S2–S3, S5 |
| [GSE233983](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233983) | Normal ageing | Six young and six old mice. Transfer and whole-section age contrasts | 1, 6, S2–S3, S5 |
| [GSE298680](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE298680) | 6-OHDA striatal RNA | 24 sections from six mice. Fixed WT reference | 1, S2–S3 |
| [GSE220442](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE220442) | Human middle temporal gyrus | Reference removal and restoration with six donors, one held out per fit | 4 |
| [Mendeley Data v1](https://data.mendeley.com/datasets/w7nw4km7xd/1) | 6-OHDA paired RNA and MSI | 7,111 sites in three other mice. Separate fit on two mice and prediction in the third | 1, 6a–c, S4 |

## Wild-type reference and disease comparisons

The 5xFAD study contributed 51,351 cortical sites on 20 slides. The five test folds included 4,864 WT sites and 13,901 5xFAD sites. In each fold the training, calibration and test sets had disjoint slides and mice. The 80 mice in this study include both genotypes. The count of 80 AD-model mice across the three studies comprises 42 5xFAD, 6 AppNL-G-F and 32 APP23 mice.

For 5xFAD, we reconstructed binary plaque labels from the Amylo-Glo maps in Supplementary Fig. 54a of [Miyoshi et al.](https://doi.org/10.1038/s41588-024-01961-x). Among 10,573 labelled cortical sites in 16 mice, 601 positive and 732 distant sites from 14 mice on eight slides met the matching criteria. A zero label records the map colour. The maps do not provide quantitative plaque areas for our comparison. In AppNL-G-F, the study supplied a plaque index. We compared 315 high–low pairs from six disease mice.

For the external RNA studies, we retained the model and calibration of the first WT fold. The transfer benchmark used 2,053 WT sites in AppNL-G-F, 4,222 WT sites in APP23, 1,536 sites in the ageing study and 3,072 in the striatal RNA study. The expanded comparisons in Fig. 6g use different subsets. The APP23 cortical analysis used 69,026 sites and checked regional sums against [Zenodo record 23022287](https://doi.org/10.5281/zenodo.23022287). Ageing was assessed in whole sections (46,147 sites). These studies were examined during development.

## Human cortex

The reference-removal analysis held out one of six middle temporal gyrus donors at a time. The age-matched AD comparison used a separate human study. The conditional mean was fitted on human controls outside each test pair's slides. The 4,167 human site pairs in Fig. 5e illustrate within-species deviations.

## Parkinson's disease models

The RNA transfer cohort comprised three control and three mildly lesioned mice, each contributing four striatal sections. Section summaries are repeated observations within mice. In a separate [RNA–MSI study](https://doi.org/10.1038/s41587-023-01937-y), mPD1, mPD3 and mPD4 contributed 2,206, 2,526 and 2,379 paired sites. Targets were intensities of ions associated with dopamine and 3-methoxytyramine. RNA predictions underestimated the measured intact–lesioned contrast.

## Reuse

Follow each original repository's terms and cite the source study. See the [input guide](input_format.md) for new sections. The [WT evaluation](../reproduction/README.md) starts with processed fold arrays that are separate from the package.
