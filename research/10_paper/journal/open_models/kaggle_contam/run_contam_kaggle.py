"""Kaggle runner for the contamination probes (CONTAM_PLAN.md), used after the Colab runtimes failed (OM_DEVIATIONS D3).
Two T4s: one Ollama server per GPU (CUDA_VISIBLE_DEVICES pinned, so each model runs on a single T4 exactly as on Colab).
O1 = qwen2.5:14b-instruct (Q4_K_M) on GPU0, O2 = llama3.1:8b-instruct-q8_0 on GPU1; both via Modelfile variants num_ctx 16384,
temperature 0. Frozen scripts are verified against both freeze files before any probe. Outputs -> /kaggle/working/outputs.
The bundle (licence-gated excerpts) is unpacked outside /kaggle/working so it never becomes kernel output."""
import glob, hashlib, os, subprocess, sys, time
W = '/kaggle/working'; OUT = W + '/outputs'; os.makedirs(OUT, exist_ok=True)
WORK = '/tmp/work'; OM = WORK + '/research/10_paper/journal/open_models'
BUNDLE_SHA = '9d7bcbbdca9581c4e6078a688c2f9286cb50152a93b7cbdd1335d8455b4a9743'
DEADLINE = time.time() + 11 * 3600

def sh(c, env=None):
    r = subprocess.run(c, shell=True, capture_output=True, text=True, env=env)
    print('$', c, '\n', r.stdout[-2500:], r.stderr[-1200:], flush=True); return r

src = glob.glob('/kaggle/input/**/R1_open_models_bundle.zip.bin', recursive=True)[0]; DS = os.path.dirname(src)
assert hashlib.sha256(open(src, 'rb').read()).hexdigest() == BUNDLE_SHA, 'bundle hash mismatch'
sh(f'rm -rf {WORK} && mkdir -p {WORK} && cd {WORK} && cp "{src}" b.zip && unzip -q b.zip && rm b.zip')
for f in ('CONTAM_PLAN.md', 'run_contam.py', 'score_contam.py', 'test_score_contam.py', 'contam_plan_freeze.sha256'):
    sh(f'cp "{DS}/{f}" "{OM}/{f}"')
r = sh(f'cd "{OM}/.." && sha256sum -c open_models/om_plan_freeze.sha256 open_models/contam_plan_freeze.sha256')
assert r.returncode == 0, 'freeze check failed'
sh('nvidia-smi --query-gpu=index,name,memory.total --format=csv')
sh('apt-get install -y -qq zstd > /dev/null 2>&1; curl -fsSL https://ollama.com/install.sh | sh > /tmp/ollama_install.log 2>&1; tail -1 /tmp/ollama_install.log; ollama --version')
servers = []
for gpu, port in ((0, 11434), (1, 11435)):
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(gpu), OLLAMA_HOST=f'127.0.0.1:{port}')
    servers.append(subprocess.Popen(['ollama', 'serve'], env=env, stdout=open(f'{W}/ollama_gpu{gpu}.log', 'w'), stderr=subprocess.STDOUT))
time.sleep(12)
cli = dict(os.environ, OLLAMA_HOST='127.0.0.1:11434')
for m in ('qwen2.5:14b-instruct', 'llama3.1:8b-instruct-q8_0'):
    sh(f'ollama pull {m} > /dev/null 2>&1; echo pulled {m} rc=$?', env=cli)
    open('/tmp/Modelfile', 'w').write(f'FROM {m}\nPARAMETER num_ctx 16384\nPARAMETER temperature 0\n')
    sh(f'ollama create {m.replace(":", "-")}-long -f /tmp/Modelfile > /dev/null 2>&1; echo created rc=$?', env=cli)
sh('ollama list', env=cli)
for g in (0, 1):
    r = sh(f'grep -m1 "inference compute" {W}/ollama_gpu{g}.log')
    assert 'library=CUDA' in r.stdout and 'library=cpu' not in r.stdout, f'GPU{g} not detected by Ollama'
jobs = []
for coder, model, port in (('O1', 'qwen2.5-14b-instruct-long', 11434), ('O2', 'llama3.1-8b-instruct-q8_0-long', 11435)):
    cmd = [sys.executable, '-I', '-B', 'run_contam.py', '--model', model, '--coder', coder, '--base-url', f'http://127.0.0.1:{port}/v1', '--out-dir', OUT]
    jobs.append((coder, subprocess.Popen(cmd, cwd=OM, stdout=open(f'{W}/run_contam_{coder}.log', 'w'), stderr=subprocess.STDOUT)))
while any(p.poll() is None for _, p in jobs):
    if time.time() > DEADLINE:
        for _, p in jobs: p.terminate()
        print('DEADLINE: terminated (outputs are resume-safe)', flush=True); break
    time.sleep(60)
    print(time.strftime('%H:%M'), {c: sum(1 for _ in open(f'{OUT}/contam_{c}.csv')) - 1 if os.path.exists(f'{OUT}/contam_{c}.csv') else 0 for c, _ in jobs}, flush=True)
for c, p in jobs: print(c, 'exit', p.poll())
sh(f'cd {OUT} && wc -l * && sha256sum *; tail -3 {W}/run_contam_O1.log {W}/run_contam_O2.log; ollama --version')
print('KAGGLE_CONTAM_DONE')
