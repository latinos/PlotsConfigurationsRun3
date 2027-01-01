/*
  Run 3 fake-rate reader (fake-lepton transfer factor for the "Fake" sample).

  To have the complete formulas:
  https://github.com/latinos/LatinoAnalysis/blob/master/NanoGardener/python/modules/LeptonFakeWMaker.py
  https://github.com/latinos/LatinoAnalysis/blob/UL_production/NanoGardener/python/data/formulasToAdd_FAKE_Full2018v9.py

  Constructor:
    fake_rate_reader(ele_WP, muon_WP, kind, nLeptons, electron_tight_charge, fake_rate_base, year = "")

  Input files are read from  <fake_rate_base>/<year>/<WP>/  (year may be empty):
    MuonFR_jet{20,30,40}.root, EleFR_jet{20,30,40}.root -> "FR_pT_eta_EWKcorr"
    MuonPR.root, ElePR.root                             -> "h_Muon_signal_pt_eta_bin", "h_Ele_signal_pt_eta_bin"

  Nominal: jet pT threshold 30 GeV for both flavours.

  Supported kinds (the returned value for every kind but "nominal" is variation / nominal):
    nominal
    EleUp, EleDown, MuUp, MuDown                  jet pT threshold 40 (Up) / 20 (Down) GeV for one flavour
    StatEleUp, StatEleDown, StatMuUp, StatMuDown  fake rate +- its statistical uncertainty for one flavour
    EWKEleUp, EWKEleDown, EWKMuUp, EWKMuDown      fake rate with the EWK (DY+W+jets) subtraction varied
                                                  (jet30 histograms "FR_pT_eta_EWKcorr_EWK10Up/Down",
                                                  or the older "..._EWK5Up/Down" names). If a file does
                                                  not contain them, the variation is 1 (no effect) and a
                                                  warning is printed when the reader is created.
*/


#ifndef FAKERATEREADER
#define FAKERATEREADER

#include "TSystem.h"

#include <iostream>
#include <vector>
#include <utility>
#include <algorithm>
#include <iterator>
#include <stdexcept>

#include "TLorentzVector.h"
#include "TMath.h"

#include "TH2D.h"
#include "TFile.h"
#include <map>

#include "ROOT/RVec.hxx"

using namespace ROOT;
using namespace ROOT::VecOps;

using namespace std;

typedef std::map<std::string,std::map<std::string,std::string>> map_dict;

class fake_rate_reader{
public:

  fake_rate_reader( TString ele_WP, TString muon_WP, TString kind, uint nLeptons, TString electron_tight_charge, TString mkShapesRDF_base, TString year = "" );

  std::tuple<double,double> GetRate(TH2F* fake_rate_histo, double pt, double eta, double lepton_pt_max);
  float GetFR_2l( double pt1 , double eta1, double pdg1, double isTight1, double pt2 , double eta2, double pdg2, double isTight2, TH2F* fake_rate_ele_, TH2F* fake_rate_muon_, TString stat);
  float GetFR_3l( double pt1 , double eta1, double pdg1, double isTight1, double pt2 , double eta2, double pdg2, double isTight2, double pt3 , double eta3, double pdg3, double isTight3, TH2F* fake_rate_ele_, TH2F* fake_rate_muon_, TString stat);

  unsigned int nLeptons_;
  TString      electron_tight_charge_;
  std::string  SF_type_;
  TString      ele_WP_;
  TString      muon_WP_;
  TString      kind_;
  TString      mkShapesRDF_base_;
  TString      year_;

  map_dict fake_rate_reader_map_;

  TH2F* fake_rate_muon_20_;
  TH2F* fake_rate_muon_30_;
  TH2F* fake_rate_muon_40_;

  TH2F* fake_rate_ele_20_;
  TH2F* fake_rate_ele_30_;
  TH2F* fake_rate_ele_40_;

  // EWK-subtraction variations (jet pT 30 GeV); nullptr if not available in the input files
  TH2F* fake_rate_muon_30_EWKUp_;
  TH2F* fake_rate_muon_30_EWKDown_;
  TH2F* fake_rate_ele_30_EWKUp_;
  TH2F* fake_rate_ele_30_EWKDown_;

  TH2F* prompt_rate_muon_;
  TH2F* prompt_rate_ele_;

  int   isTight_[3];

  float operator()(RVecI Lepton_pdgId,
                   RVecF Lepton_pt,
                   RVecF Lepton_eta,
                   RVecI Lepton_isTightMuon,
                   RVecI Lepton_isTightElectron,
                   RVecI Lepton_muonIdx,
                   RVecF CleanJet_pt,
                   int   nCleanJet
                   ){

    isTight_[0] = 0;
    isTight_[1] = 0;
    isTight_[2] = 0;

    // Build tight lepton definitions
    for (unsigned int i = 0; i < nLeptons_ ; i++) {
      // Case electron
      if (TMath::Abs(Lepton_pdgId[i]) == 11)
        if (Lepton_isTightElectron[i] == 1)
          isTight_[i] = 1;
      // Case muon
      if (TMath::Abs(Lepton_pdgId[i]) == 13)
        if (Lepton_isTightMuon[i] == 1)
          isTight_[i] = 1;
    }

    if (nLeptons_ != 2 && nLeptons_ != 3){
      std::cout << "nLeptons != [2,3] not implemented" << std::endl;
      return -1;
    }

    // Nominal: same jet pT threshold for all jet bins, 30 GeV
    float fakeWeight = Weight(Lepton_pt, Lepton_eta, Lepton_pdgId, fake_rate_ele_30_, fake_rate_muon_30_, "Nominal");

    if (kind_ == "nominal") return fakeWeight;

    // Pick the histograms and the statistical-variation flag for the requested kind
    TH2F*   h_ele  = fake_rate_ele_30_;
    TH2F*   h_muon = fake_rate_muon_30_;
    TString stat   = "Nominal";

    if      (kind_ == "EleUp")        h_ele  = fake_rate_ele_40_;   // jet pT threshold 40 GeV for electrons
    else if (kind_ == "EleDown")      h_ele  = fake_rate_ele_20_;   // jet pT threshold 20 GeV for electrons
    else if (kind_ == "MuUp")         h_muon = fake_rate_muon_40_;  // jet pT threshold 40 GeV for muons
    else if (kind_ == "MuDown")       h_muon = fake_rate_muon_20_;  // jet pT threshold 20 GeV for muons
    else if (kind_ == "StatEleUp")    stat   = "EleUp";
    else if (kind_ == "StatEleDown")  stat   = "EleDown";
    else if (kind_ == "StatMuUp")     stat   = "MuUp";
    else if (kind_ == "StatMuDown")   stat   = "MuDown";
    else if (kind_ == "EWKEleUp"   || kind_ == "EWKEleDown" ||
             kind_ == "EWKMuUp"    || kind_ == "EWKMuDown"){
      TH2F* h_var = nullptr;
      if      (kind_ == "EWKEleUp")   h_var = fake_rate_ele_30_EWKUp_;
      else if (kind_ == "EWKEleDown") h_var = fake_rate_ele_30_EWKDown_;
      else if (kind_ == "EWKMuUp")    h_var = fake_rate_muon_30_EWKUp_;
      else if (kind_ == "EWKMuDown")  h_var = fake_rate_muon_30_EWKDown_;
      // Variation not available in the input files: no effect
      if (h_var == nullptr) return (fakeWeight != 0.) ? 1. : 0.;
      if (kind_.BeginsWith("EWKEle")) h_ele  = h_var;
      else                            h_muon = h_var;
    }
    else {
      std::cout << "kind_ not known: " << kind_ << std::endl;
      return -1;
    }

    if (fakeWeight == 0.) return 0.;

    float num = Weight(Lepton_pt, Lepton_eta, Lepton_pdgId, h_ele, h_muon, stat);
    return num / fakeWeight;
  }

private:

  float Weight(const RVecF& Lepton_pt, const RVecF& Lepton_eta, const RVecI& Lepton_pdgId,
               TH2F* h_ele, TH2F* h_muon, TString stat){
    if (nLeptons_ == 2)
      return GetFR_2l(Lepton_pt[0], Lepton_eta[0], Lepton_pdgId[0], isTight_[0],
                      Lepton_pt[1], Lepton_eta[1], Lepton_pdgId[1], isTight_[1],
                      h_ele, h_muon, stat);
    return GetFR_3l(Lepton_pt[0], Lepton_eta[0], Lepton_pdgId[0], isTight_[0],
                    Lepton_pt[1], Lepton_eta[1], Lepton_pdgId[1], isTight_[1],
                    Lepton_pt[2], Lepton_eta[2], Lepton_pdgId[2], isTight_[2],
                    h_ele, h_muon, stat);
  }

  static TString JoinPath(TString base, TString year, TString wp, TString file){
    TString path = base;
    if (year != "") { if (!path.EndsWith("/")) path += "/"; path += year; }
    if (!path.EndsWith("/")) path += "/";
    path += wp + "/" + file;
    return path;
  }

  // Histogram that must exist: stop with a clear message otherwise
  static TH2F* GetRequired(TString file_name, TString histo_name){
    TFile* f = TFile::Open(file_name);
    if (!f || f->IsZombie())
      throw std::runtime_error(("fake_rate_reader: cannot open " + file_name).Data());
    TH2F* h = (TH2F*) f->Get(histo_name);
    if (!h)
      throw std::runtime_error(("fake_rate_reader: histogram " + histo_name + " not found in " + file_name).Data());
    h = (TH2F*) h->Clone();
    h->SetDirectory(0);
    f->Close();
    return h;
  }

  // Optional histogram: first of the names found, nullptr if none
  static TH2F* GetOptional(TString file_name, std::vector<TString> histo_names){
    TFile* f = TFile::Open(file_name);
    if (!f || f->IsZombie()) return nullptr;
    TH2F* h = nullptr;
    for (auto& name : histo_names){
      TH2F* tmp = (TH2F*) f->Get(name);
      if (tmp){ h = (TH2F*) tmp->Clone(); h->SetDirectory(0); break; }
    }
    f->Close();
    return h;
  }
};


// Read fake and prompt rate histograms
fake_rate_reader::fake_rate_reader( TString ele_WP,
                                    TString muon_WP,
                                    TString kind,
                                    uint    nLeptons,
                                    TString electron_tight_charge,
                                    TString mkShapesRDF_base,
                                    TString year
                                    ){

  cout << "Ele WP:               " << ele_WP           << endl;
  cout << "Muon WP:              " << muon_WP          << endl;
  cout << "Kind:                 " << kind             << endl;
  cout << "nLeptons:             " << nLeptons         << endl;
  cout << "Fake rates directory: " << mkShapesRDF_base << endl;
  cout << "Year:                 " << year             << endl;

  ele_WP_                = ele_WP;
  muon_WP_               = muon_WP;
  kind_                  = kind;
  nLeptons_              = nLeptons;
  electron_tight_charge_ = electron_tight_charge;
  mkShapesRDF_base_      = mkShapesRDF_base;
  year_                  = year;

  // Fake rates
  fake_rate_muon_20_ = GetRequired(JoinPath(mkShapesRDF_base_, year_, muon_WP, "MuonFR_jet20.root"), "FR_pT_eta_EWKcorr");
  fake_rate_muon_30_ = GetRequired(JoinPath(mkShapesRDF_base_, year_, muon_WP, "MuonFR_jet30.root"), "FR_pT_eta_EWKcorr");
  fake_rate_muon_40_ = GetRequired(JoinPath(mkShapesRDF_base_, year_, muon_WP, "MuonFR_jet40.root"), "FR_pT_eta_EWKcorr");

  fake_rate_ele_20_  = GetRequired(JoinPath(mkShapesRDF_base_, year_, ele_WP,  "EleFR_jet20.root"),  "FR_pT_eta_EWKcorr");
  fake_rate_ele_30_  = GetRequired(JoinPath(mkShapesRDF_base_, year_, ele_WP,  "EleFR_jet30.root"),  "FR_pT_eta_EWKcorr");
  fake_rate_ele_40_  = GetRequired(JoinPath(mkShapesRDF_base_, year_, ele_WP,  "EleFR_jet40.root"),  "FR_pT_eta_EWKcorr");

  // Prompt rates
  prompt_rate_muon_  = GetRequired(JoinPath(mkShapesRDF_base_, year_, muon_WP, "MuonPR.root"), "h_Muon_signal_pt_eta_bin");
  prompt_rate_ele_   = GetRequired(JoinPath(mkShapesRDF_base_, year_, ele_WP,  "ElePR.root"),  "h_Ele_signal_pt_eta_bin");

  // EWK-subtraction variations, if present (current name first, older name as fallback)
  fake_rate_muon_30_EWKUp_   = GetOptional(JoinPath(mkShapesRDF_base_, year_, muon_WP, "MuonFR_jet30.root"), {"FR_pT_eta_EWKcorr_EWK10Up",   "FR_pT_eta_EWKcorr_EWK5Up"});
  fake_rate_muon_30_EWKDown_ = GetOptional(JoinPath(mkShapesRDF_base_, year_, muon_WP, "MuonFR_jet30.root"), {"FR_pT_eta_EWKcorr_EWK10Down", "FR_pT_eta_EWKcorr_EWK5Down"});
  fake_rate_ele_30_EWKUp_    = GetOptional(JoinPath(mkShapesRDF_base_, year_, ele_WP,  "EleFR_jet30.root"),  {"FR_pT_eta_EWKcorr_EWK10Up",   "FR_pT_eta_EWKcorr_EWK5Up"});
  fake_rate_ele_30_EWKDown_  = GetOptional(JoinPath(mkShapesRDF_base_, year_, ele_WP,  "EleFR_jet30.root"),  {"FR_pT_eta_EWKcorr_EWK10Down", "FR_pT_eta_EWKcorr_EWK5Down"});

  if (kind_.BeginsWith("EWKEle") && (!fake_rate_ele_30_EWKUp_ || !fake_rate_ele_30_EWKDown_))
    cout << "WARNING: EWK-subtraction variation histograms not found for electrons; " << kind_ << " has no effect" << endl;
  if (kind_.BeginsWith("EWKMu")  && (!fake_rate_muon_30_EWKUp_ || !fake_rate_muon_30_EWKDown_))
    cout << "WARNING: EWK-subtraction variation histograms not found for muons; " << kind_ << " has no effect" << endl;
}


// Get fake rate and its statistical uncertainty
std::tuple<double,double>
fake_rate_reader::GetRate(TH2F* fake_rate_histo,
                          double pt,
                          double eta,
                          double lepton_pt_max){

  double aeta = abs(eta);
  int nbinsx  = fake_rate_histo->GetNbinsX();

  if (lepton_pt_max <= 0.){
    lepton_pt_max = fake_rate_histo->GetXaxis()->GetBinCenter(nbinsx);
  }

  double rate_value = fake_rate_histo->GetBinContent(fake_rate_histo->FindBin(min(pt, lepton_pt_max), aeta));
  double rate_error = fake_rate_histo->GetBinError  (fake_rate_histo->FindBin(min(pt, lepton_pt_max), aeta));

  std::tuple<double,double> rate_and_error = std::make_tuple(rate_value,rate_error);

  return rate_and_error;
}


// Get fake rate for 2-leptons events
float
fake_rate_reader::GetFR_2l( double pt1 , double eta1, double pdg1, double isTight1,
                            double pt2 , double eta2, double pdg2, double isTight2,
                            TH2F* fake_rate_ele_, TH2F*  fake_rate_muon_,
                            TString stat
                            ){

  double p1  = 1.; // leading lepton prompt rate
  double f1  = 0.; // leading lepton fake rate
  double pE1 = 0.; // leading lepton prompt rate statistical uncertainty
  double fE1 = 0.; // leading lepton fake rate statistical uncertainty
  double prompt_probability1 = 1.;
  double fake_probability1   = 0.;

  double p2  = 1.; // sub-leading lepton prompt rate
  double f2  = 0.; // sub-leading lepton fake rate
  double pE2 = 0.; // sub-leading lepton prompt rate statistical uncertainty
  double fE2 = 0.; // sub-leading lepton fake rate statistical uncertainty
  double prompt_probability2 = 1.;
  double fake_probability2   = 0.;

  // Leading lepton
  if (abs(pdg1) == 11){
    std::tuple<double,double> p = GetRate(prompt_rate_ele_,  pt1, eta1, -999.);
    p1  = std::get<0>(p);
    pE1 = std::get<1>(p);
    std::tuple<double,double> f = GetRate(fake_rate_ele_,    pt1, eta1,   35.);
    f1  = std::get<0>(f);
    fE1 = std::get<1>(f);

    if      (stat == "EleUp")   f1 = f1 + fE1;
    else if (stat == "EleDown") f1 = f1 - fE1;
  }
  else if (abs(pdg1) == 13){
    std::tuple<double,double> p = GetRate(prompt_rate_muon_,  pt1, eta1, -999.);
    p1  = std::get<0>(p);
    pE1 = std::get<1>(p);
    std::tuple<double,double> f = GetRate(fake_rate_muon_,    pt1, eta1,   35.);
    f1  = std::get<0>(f);
    fE1 = std::get<1>(f);

    if      (stat == "MuUp")   f1 = f1 + fE1;
    else if (stat == "MuDown") f1 = f1 - fE1;
  }

  // Sub-leading lepton
  if (abs(pdg2) == 11){
    std::tuple<double,double> p = GetRate(prompt_rate_ele_,  pt2, eta2, -999.);
    p2  = std::get<0>(p);
    pE2 = std::get<1>(p);
    std::tuple<double,double> f = GetRate(fake_rate_ele_,    pt2, eta2,   35.);
    f2  = std::get<0>(f);
    fE2 = std::get<1>(f);

    if      (stat == "EleUp")   f2 = f2 + fE2;
    else if (stat == "EleDown") f2 = f2 - fE2;
  }
  else if (abs(pdg2) == 13){
    std::tuple<double,double> p = GetRate(prompt_rate_muon_,  pt2, eta2, -999.);
    p2  = std::get<0>(p);
    pE2 = std::get<1>(p);
    std::tuple<double,double> f = GetRate(fake_rate_muon_,    pt2, eta2,  35.);
    f2  = std::get<0>(f);
    fE2 = std::get<1>(f);

    if      (stat == "MuUp")   f2 = f2 + fE2;
    else if (stat == "MuDown") f2 = f2 - fE2;
  }

  // Compute per-lepton probabilities
  int nTight = 0;
  if (isTight1 == 1){
    ++nTight;
    prompt_probability1 = p1*(1. - f1) / (p1 - f1);
    fake_probability1   = f1*(1. - p1) / (p1 - f1);
  }
  else{
    prompt_probability1 = p1*f1 / (p1 - f1);
    fake_probability1   = f1*p1 / (p1 - f1);
  }

  if (isTight2 == 1){
    ++nTight;
    prompt_probability2 = p2*(1. - f2) / (p2 - f2);
    fake_probability2   = f2*(1. - p2) / (p2 - f2);
  }
  else{
    prompt_probability2 = p2*f2 / (p2 - f2);
    fake_probability2   = f2*p2 / (p2 - f2);
  }

  // Per-event weight
  float PF = prompt_probability1*fake_probability2; // leading prompt - sub-leading fake
  float FP = fake_probability1*prompt_probability2; // leading fake - sub-leading prompt
  float FF = fake_probability1*fake_probability2;   // both fake

  if (nTight == 1)
    FF *= -1.;
  else{
    PF *= -1.;
    FP *= -1.;
  }

  float sf = PF + FP + FF;

  return sf;
}


// Get fake rate for 3-leptons events
float
fake_rate_reader::GetFR_3l( double pt1 , double eta1, double pdg1, double isTight1,
                            double pt2 , double eta2, double pdg2, double isTight2,
                            double pt3 , double eta3, double pdg3, double isTight3,
                            TH2F* fake_rate_ele_, TH2F*  fake_rate_muon_,
                            TString stat
                            ){

  double p[3]   = {1., 1., 1.}; // prompt rates
  double f[3]   = {0., 0., 0.}; // fake rates
  double pt[3]  = {pt1, pt2, pt3};
  double eta[3] = {eta1, eta2, eta3};
  double pdg[3] = {pdg1, pdg2, pdg3};
  double tgt[3] = {isTight1, isTight2, isTight3};
  double prompt_probability[3] = {1., 1., 1.};
  double fake_probability[3]   = {0., 0., 0.};

  for (int i = 0; i < 3; i++){
    if (abs(pdg[i]) == 11){
      p[i] = std::get<0>(GetRate(prompt_rate_ele_, pt[i], eta[i], -999.));
      std::tuple<double,double> fr = GetRate(fake_rate_ele_, pt[i], eta[i], 35.);
      f[i] = std::get<0>(fr);
      if      (stat == "EleUp")   f[i] = f[i] + std::get<1>(fr);
      else if (stat == "EleDown") f[i] = f[i] - std::get<1>(fr);
    }
    else if (abs(pdg[i]) == 13){
      p[i] = std::get<0>(GetRate(prompt_rate_muon_, pt[i], eta[i], -999.));
      std::tuple<double,double> fr = GetRate(fake_rate_muon_, pt[i], eta[i], 35.);
      f[i] = std::get<0>(fr);
      if      (stat == "MuUp")   f[i] = f[i] + std::get<1>(fr);
      else if (stat == "MuDown") f[i] = f[i] - std::get<1>(fr);
    }
  }

  // Compute per-lepton probabilities
  int nTight = 0;
  for (int i = 0; i < 3; i++){
    if (tgt[i] == 1){
      ++nTight;
      prompt_probability[i] = p[i]*(1. - f[i]) / (p[i] - f[i]);
      fake_probability[i]   = f[i]*(1. - p[i]) / (p[i] - f[i]);
    }
    else{
      prompt_probability[i] = p[i]*f[i] / (p[i] - f[i]);
      fake_probability[i]   = f[i]*p[i] / (p[i] - f[i]);
    }
  }

  // Per-event weight; letters indicate whether the lepton is prompt (P) or fake (F)
  float PPF = prompt_probability[0]*prompt_probability[1]*fake_probability[2];
  float PFP = prompt_probability[0]*fake_probability[1]*prompt_probability[2];
  float FPP = fake_probability[0]*prompt_probability[1]*prompt_probability[2];

  float PFF = prompt_probability[0]*fake_probability[1]*fake_probability[2];
  float FPF = fake_probability[0]*prompt_probability[1]*fake_probability[2];
  float FFP = fake_probability[0]*fake_probability[1]*prompt_probability[2];

  float FFF = fake_probability[0]*fake_probability[1]*fake_probability[2];

  if (nTight == 1 || nTight == 3){
    PPF *= -1.;
    PFP *= -1.;
    FPP *= -1.;
    FFF *= -1.;
  }
  else{
    PFF *= -1.;
    FPF *= -1.;
    FFP *= -1.;
  }

  float sf = PPF+PFP+FPP + PFF+FPF+FFP + FFF;

  return sf;
}

#endif
