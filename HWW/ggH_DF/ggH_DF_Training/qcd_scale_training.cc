// NN-training datasets: QCD scale weight stored in the trees.
//  - samples with LHE scale weights (array column): up = LHEScaleWeight[0], down = LHEScaleWeight[n-1]
//  - ggWW: its files store LHEScaleWeight as a scalar with nLHEScaleWeight = 0 -> lnN 1.15 (up 1.15, down 1/1.15)
#ifndef QCD_SCALE_TRAINING_CC
#define QCD_SCALE_TRAINING_CC

#include "ROOT/RVec.hxx"

template <typename T, typename N>
double qcdScaleTraining(const ROOT::RVec<T> &w, N n, bool up)
{
  if (n <= 0 || w.size() == 0)
    return up ? 1.15 : 1.0 / 1.15;
  return up ? w[0] : w[n - 1];
}

template <typename N>
double qcdScaleTraining(double, N, bool up)
{
  return up ? 1.15 : 1.0 / 1.15;
}

#endif
