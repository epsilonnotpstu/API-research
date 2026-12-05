"""Kaggle runner for kind coder O4 (OM_PLAN; prompt variant b), from item 1, after the Colab GPU became unavailable (OM_DEVIATIONS D4).
One T4 (CUDA_VISIBLE_DEVICES=0), qwen2.5:14b-instruct (Q4_K_M) via Modelfile num_ctx 16384, temperature 0, --ctx-chars 45000 (D1).
Frozen scripts verified before running. Outputs -> /kaggle/working/outputs. Bundle unpacked outside /kaggle/working."""
import glob, hashlib, os, subprocess, sys, time
W = '/kaggle/working'; OUT = W + '/outputs'; os.makedirs(OUT, exist_ok=True)
WORK = '/tmp/work'; OM = WORK + '/research/10_paper/journal/open_models'
BUNDLE_SHA = '9d7bcbbdca9581c4e6078a688c2f9286cb50152a93b7cbdd1335d8455b4a9743'
DEADLINE = time.time() + 11 * 3600

def sh(c, env=None):
    r = subprocess.run(c, shell=True, capture_output=True, text=True, env=env)
    print('$', c, '\n', r.stdout[-2500:], r.stderr[-1200:], flush=True); return r

src = glob.glob('/kaggle/input/**/R1_open_models_bundle.zip.bin', recursive=True)[0]
assert hashlib.sha256(open(src, 'rb').read()).hexdigest() == BUNDLE_SHA, 'bundle hash mismatch'
sh(f'rm -rf {WORK} && mkdir -p {WORK} && cd {WORK} && cp "{src}" b.zip && unzip -q b.zip && rm b.zip && rm -rf "{OM}/outputs" && ln -s {OUT} "{OM}/outputs"')
assert sh(f'cd "{OM}/.." && sha256sum -c open_models/om_plan_freeze.sha256').returncode == 0, 'freeze check failed'
sh('apt-get install -y -qq zstd > /dev/null 2>&1; curl -fsSL https://ollama.com/install.sh | sh > /tmp/ollama_install.log 2>&1; tail -1 /tmp/ollama_install.log; ollama --version')
env = dict(os.environ, CUDA_VISIBLE_DEVICES='0', OLLAMA_HOST='127.0.0.1:11434')
srv = subprocess.Popen(['ollama', 'serve'], env=env, stdout=open(f'{W}/ollama.log', 'w'), stderr=subprocess.STDOUT); time.sleep(12)
sh('ollama pull qwen2.5:14b-instruct > /dev/null 2>&1; echo pulled rc=$?', env=env)
open('/tmp/Modelfile', 'w').write('FROM qwen2.5:14b-instruct\nPARAMETER num_ctx 16384\nPARAMETER temperature 0\n')
sh('ollama create qwen2.5-14b-instruct-long -f /tmp/Modelfile > /dev/null 2>&1; echo created rc=$?; ollama list', env=env)
r = sh(f'grep -m1 "inference compute" {W}/ollama.log')
assert 'library=CUDA' in r.stdout, 'GPU not detected by Ollama'
p = subprocess.Popen([sys.executable, '-I', '-B', 'run_kind_coder.py', '--model', 'qwen2.5-14b-instruct-long', '--coder', 'O4',
                      '--prompt-variant', 'b', '--ctx-chars', '45000'], cwd=OM, stdout=open(f'{W}/run_o4.log', 'w'), stderr=subprocess.STDOUT)
while p.poll() is None:
    if time.time() > DEADLINE:
        p.terminate(); print('DEADLINE: terminated (resume-safe)', flush=True); break
    time.sleep(60)
    n = sum(1 for _ in open(f'{OUT}/codes_O4.csv')) - 1 if os.path.exists(f'{OUT}/codes_O4.csv') else 0
    print(time.strftime('%H:%M'), 'O4 rows', n, flush=True)
print('exit', p.poll())
sh(f'cd {OUT} && wc -l * && sha256sum *; tail -3 {W}/run_o4.log; ollama --version')
print('KAGGLE_O4_DONE')
