from pathlib import Path
import argparse
import json
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PACKAGE = ROOT / '凭据管理系统_R455维护版'
BASE = PACKAGE / 'base'


def main():
    parser = argparse.ArgumentParser(description='使用当前项目的本机依赖启动 R455 合成研究环境')
    parser.add_argument('--no-browser', action='store_true')
    parser.add_argument('--check', action='store_true', help='只校验维护版、依赖文件和模型摘要')
    parser.add_argument('--data-dir', type=Path,
                        default=Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'CredentialResearchDesktopR455')
    args = parser.parse_args()
    data = args.data_dir.resolve()
    subprocess.run([sys.executable, '-B', str(PACKAGE / 'verify.py')], check=True, cwd=PACKAGE)
    sys.path.insert(0, str(BASE))
    import maintenance
    import sc_identity
    import local_inference

    sc_identity.DIST = ROOT / 'auth-lifecycle' / '.runtime' / 'l1' / 'dist'
    local_inference.DIR = ROOT / '业务验收依赖' / 'Qwen2.5-0.5B-Instruct'
    files = [sc_identity.DIST / 'keycloak/keycloak-26.8.1/lib/quarkus-run.jar',
             sc_identity.DIST / 'keycloak/keycloak-26.8.1/conf/cache-ispn.xml',
             sc_identity.DIST / 'java/jdk-21.0.9+10-jre/bin/java.exe',
             sc_identity.NODE_DEPS / 'playwright/package.json']
    hashes = json.loads((BASE / 'sc_model.json').read_bytes())['hashes']
    missing = [str(p) for p in files + [local_inference.DIR / name for name in hashes] if not p.is_file()]
    if missing:
        raise SystemExit('缺少本机验收依赖\n' + '\n'.join(missing))
    if args.check:
        for name, expected in hashes.items():
            if local_inference.fingerprint(local_inference.DIR / name) != expected:
                raise SystemExit('模型摘要不匹配 ' + name)
        print('本机依赖文件存在，模型摘要校验通过。')
        return
    os.chdir(BASE)
    maintenance.start(data, args.no_browser)


if __name__ == '__main__':
    main()
