# syntax check of the page's script
PYTHONIOENCODING=utf-8 python - "$1" <<'P' > _chk.mjs
import re,sys
print(re.search(r'<script type="module">(.*?)</script>', open(sys.argv[1],encoding='utf-8').read(), re.S).group(1))
P
node --check _chk.mjs; rm -f _chk.mjs
