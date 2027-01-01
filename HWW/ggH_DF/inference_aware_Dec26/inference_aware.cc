#ifndef INFERENCE_AWARE_GGH_DEC26
#define INFERENCE_AWARE_GGH_DEC26

// Inference-aware discriminants, Dec26 trainings (all Run 3 eras together, 50 optimization trials).
// The generated_code headers are copies of those in
// /eos/user/s/squinto/SWAN_projects/ML/inference_aware_trainings
#include "inference_aware_ggH_0j_pt2lt20_3feat_Dec26_optimized.h"
#include "inference_aware_ggH_0j_pt2ge20_3feat_Dec26_optimized.h"
#include "inference_aware_ggH_1j_pt2lt20_3feat_Dec26_optimized.h"
#include "inference_aware_ggH_1j_pt2ge20_3feat_Dec26_optimized.h"
#include "inference_aware_ggH_2j_15feat_Dec26_optimized.h"

// inputs in the order used in the training
float inference_aware_0j_lt20(
    float drll,
    float mll,
    float mth
) {
    const float inputs[3] = {drll, mll, mth};
    return inference_aware_ggH_0j_pt2lt20_3feat_Dec26_optimized(inputs);
}

// inputs in the order used in the training
float inference_aware_0j_ge20(
    float drll,
    float mll,
    float mth
) {
    const float inputs[3] = {drll, mll, mth};
    return inference_aware_ggH_0j_pt2ge20_3feat_Dec26_optimized(inputs);
}

// inputs in the order used in the training
float inference_aware_1j_lt20(
    float drll,
    float mll,
    float mth
) {
    const float inputs[3] = {drll, mll, mth};
    return inference_aware_ggH_1j_pt2lt20_3feat_Dec26_optimized(inputs);
}

// inputs in the order used in the training
float inference_aware_1j_ge20(
    float drll,
    float mll,
    float mth
) {
    const float inputs[3] = {drll, mll, mth};
    return inference_aware_ggH_1j_pt2ge20_3feat_Dec26_optimized(inputs);
}

// inputs in the order used in the training
float inference_aware_2j(
    float drll,
    float mll,
    float mth,
    float dphill,
    float puppimet,
    float jeteta1,
    float jetpt1,
    float jeteta2,
    float jetpt2,
    float dphillmet,
    float ptll,
    float eta1,
    float eta2,
    float pt1,
    float pt2
) {
    const float inputs[15] = {drll, mll, mth, dphill, puppimet, jeteta1, jetpt1, jeteta2, jetpt2, dphillmet, ptll, eta1, eta2, pt1, pt2};
    return inference_aware_ggH_2j_15feat_Dec26_optimized(inputs);
}

#endif
