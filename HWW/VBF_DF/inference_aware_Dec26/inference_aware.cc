#ifndef INFERENCE_AWARE_VBF_DEC26
#define INFERENCE_AWARE_VBF_DEC26

// Inference-aware discriminants, Dec26 trainings (all Run 3 eras together, 50 optimization trials).
// The generated_code headers are copies of those in
// /eos/user/s/squinto/SWAN_projects/ML/inference_aware_trainings
#include "inference_aware_VBF_23feat_Dec26_optimized.h"

// inputs in the order used in the training
float inference_aware(
    float detajj,
    float dphill,
    float drll,
    float mjj,
    float ht,
    float mth,
    float mll,
    float puppimet,
    float jeteta1,
    float jeteta2,
    float jetpt1,
    float jetpt2,
    float dphillmet,
    float ptll,
    float Ctot,
    float mlj11,
    float mlj12,
    float mlj21,
    float mlj22,
    float eta1,
    float eta2,
    float pt1,
    float pt2
) {
    const float inputs[23] = {detajj, dphill, drll, mjj, ht, mth, mll, puppimet, jeteta1, jeteta2, jetpt1, jetpt2, dphillmet, ptll, Ctot, mlj11, mlj12, mlj21, mlj22, eta1, eta2, pt1, pt2};
    return inference_aware_VBF_23feat_Dec26_optimized(inputs);
}

#endif
