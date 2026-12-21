#ifndef  INFERNO_1J_LT20_3FEAT
#define  INFERNO_1J_LT20_3FEAT

#include <vector>
#include <cmath>
#include <iostream>
#include "ROOT/RVec.hxx"

#include "generated_code_inferno_1j_pt2lt20_3feat_fakes.h"

using namespace ROOT;
using namespace ROOT::VecOps;


float inferno_1j_lt20_3feat(
    float drll,
    float mll,
    float mth
) {
    float inputs[3];
    inputs[0]  = drll;
    inputs[1]  = mll;
    inputs[2]  = mth;

    return guess_Sig_1j_pt2lt20_3feat(inputs);
}

#endif
