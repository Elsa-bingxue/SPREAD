# Changes

## 0.2.4

- Add a PyPI quick start, an input and output guide, and links to the notebooks and original study records. Fitting, sampling and calibration are unchanged from 0.2.3.

## 0.2.3

- Distinguish the two PD studies in Figure 1 and the data guide. The RNA transfer study used 24 sections. A separate model predicted ion intensities in three mice with paired RNA and MSI.
- Revise the panel headings. Model fitting, calibration and scoring are unchanged.

## 0.2.2

- Document site-level prediction, count sensitivity and the samples used in each analysis.

## 0.2.1

- Streamline the project pages and software citation. Model fitting, scoring and calibration are unchanged.

## 0.2.0

- Estimate conditional programme means with a neural network and sample complete reference residuals using a local Gaussian kernel.
- Adjust residual scale for RNA depth and calibrate simultaneous intervals on separate controls.
- Add a disjoint gene panel, section-specific spatial features, score functions and a prediction command for NPZ arrays.
- Include an offline synthetic tutorial, direct links to the study archives and an evaluation script for prepared WT folds.

This version changes the model and Python interface. Earlier fitted weights and simplex projection files are incompatible.

## 0.1.0 (research prototype)

The original implementation projected conditional kernel weights onto a distribution over observed reference states using Energy geometry and a global prior.
