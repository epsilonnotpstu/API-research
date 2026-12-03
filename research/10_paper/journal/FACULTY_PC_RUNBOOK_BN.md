# Faculty GPU PC-তে R1-এর journal কাজ চালানোর নির্দেশিকা

এই repo-টা faculty PC-তে clone করে নিন। Item package-গুলো git-এ নেই, তাই আলাদাভাবে লাগবে। দুটো উপায়:
- Shared Data drive থেকে `R1_replication/R1_anon_23ef64d.tar.gz` খুলে `items/` ফোল্ডারের item-গুলো `research/08_experiments/E2_labelling/<package>/`-এ কপি করুন।
- অথবা এই machine থেকে সরাসরি `research/08_experiments/E2_labelling/` ফোল্ডারটা কপি করুন।

## ১. Open-weight LLM replication (GPU লাগবে)
**কোন model চালাবেন:** pre-registered plan আছে `open_models/OM_PLAN.md`-এ।

| GPU VRAM | Model জোড়া |
|---|---|
| ≥ ৪৮ GB | Qwen2.5-72B-Instruct আর Llama-3.3-70B-Instruct (4-bit) |
| ২৪ GB | Qwen2.5-32B-Instruct আর Gemma-2-27B-it বা Mistral-Small-24B |

**ধাপ ১: Ollama ইনস্টল করে model নামান।** (সবচেয়ে সহজ পথ; vLLM-ও চলবে।)
```
curl -fsSL https://ollama.com/install.sh | sh
ollama pull qwen2.5:72b-instruct      # বা qwen2.5:32b-instruct
ollama pull llama3.3:70b-instruct      # বা gemma2:27b
```

**ধাপ ২: চালান।** ২২২টি item; প্রতিটিতে ৩০–৯০ সেকেন্ড, তাই এক model-এ মোট ৩–৫ ঘণ্টা। মাঝপথে থামলে আবার চালালে যেখানে থেমেছিল সেখান থেকে চলবে।
```
cd research/10_paper/journal/open_models
python3 -I -B run_kind_coder.py --model qwen2.5:72b-instruct --coder O1
python3 -I -B run_kind_coder.py --model llama3.3:70b-instruct --coder O2
python3 -I -B run_kind_coder.py --model qwen2.5:72b-instruct --coder O3 --prompt-variant a
python3 -I -B run_kind_coder.py --model qwen2.5:72b-instruct --coder O4 --prompt-variant b
```
- O3 আর O4 হলো দ্বিতীয় pair: একই model, দুটি ভিন্ন prompt দিয়ে।
- O3-এর ফল O1-এর সমান হওয়ার কথা। তবু এটা আলাদা run, যাতে বোঝা যায় একই model দুবার চালালে ফল একই আসে কিনা।

**ধাপ ৩: Output freeze করে একবার score করুন।**
```
sha256sum outputs/codes_O*.csv > om_outputs_freeze.sha256
python3 -I -B score_om.py --pair O1 O2 --pair O3 O4 > om_score_output.txt
```
`om_score_output.txt` আর `outputs/` ফোল্ডার commit করুন।

## ২. Mixed-effects model (R থাকলেই চলবে, GPU লাগে না)
```
cd research/10_paper/journal/analysis
Rscript -e 'install.packages(c("lme4"), repos="https://cloud.r-project.org")'
Rscript glmm.R > glmm_output.txt
```

## ৩. Human validation (মানুষ লাগবে, GPU লাগবে না)
1. `human_validation/R1_annotation_kit.zip` দুজন annotator-কে দিন।
   - কারা: REST বা OpenAPI জানেন এমন সহকর্মী বা graduate student।
   - সময়: প্রত্যেকের প্রায় ৮–১০ ঘণ্টা।
2. প্রথমে দুজন মিলে ১০টি calibration item (`C01`–`C10`) করে আলোচনা করবেন। তারপর ১২০টি item আলাদা আলাদাভাবে।
3. দুজনের মতভেদ হওয়া item-গুলো তৃতীয় একজন মীমাংসা করবেন। তিনিও direction দেখবেন না। ফল `adjudication.csv`-এ।
4. Sheet-গুলো ফেরত পেলে `kit/`-এ রাখুন। তারপর:
```
cd research/10_paper/journal/human_validation
sha256sum kit/annotator_A.csv kit/annotator_B.csv kit/adjudication.csv > hv_outputs_freeze.sha256
python3 -I -B score_hv.py > hv_score_output.txt
```

## ৪. ভারী, ঐচ্ছিক কাজ (end-to-end replay, Docker)
বিস্তারিত পরিকল্পনা আছে `JOURNAL_PLAN_BN.md`-এর §৪-এ।
