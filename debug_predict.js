const cp = require('child_process');
const path = require('path');
const fs = require('fs');

// 1. 检查进程 99992 是否存活
try {
  const r = cp.execSync('tasklist /FI "PID eq 99992" /FO CSV /NH', { encoding: 'utf8', timeout: 5000 });
  console.log('进程 99992 状态:', r.trim());
} catch(e) {
  console.log('进程 99992 不存在或已结束');
}

// 2. 检查端口 8511 现在被谁占着
try {
  const r = cp.execSync('netstat -ano | findstr :8511', { encoding: 'utf8', timeout: 5000 });
  console.log('端口 8511:\n', r.trim());
} catch(e) {
  console.log('端口 8511 无人占用');
}

// 3. 检查 algorithm 目录下的日志
const logDir = 'c:\\Users\\86183\\project\\project\\algorithm';
try {
  const files = fs.readdirSync(logDir).filter(f => f.endsWith('.log'));
  console.log('日志文件:', files.join(', '));
  files.forEach(f => {
    const content = fs.readFileSync(path.join(logDir, f), 'utf8').slice(-500);
    console.log(`--- ${f} (tail) ---\n${content}`);
  });
} catch(e) {
  console.log('读日志出错:', e.message);
}

// 4. 直接前台启动测试
console.log('\n正在前台启动 Streamlit...');
const pythonExe = path.join(logDir, '.venv', 'Scripts', 'python.exe');
const uiPy = path.join(logDir, 'visual', 'ui_predict.py');

const child = cp.spawn(pythonExe, [
  '-m', 'streamlit', 'run', uiPy,
  '--server.port', '8511',
  '--server.headless', 'true',
  '--logger.level', 'error',
  '--theme.base', 'light',
  '--server.enableCORS', 'false',
  '--server.enableXsrfProtection', 'false',
  '--server.corsAllowedOrigins', '*'
], { cwd: logDir, stdio: ['ignore', 'pipe', 'pipe'] });

let output = '';
child.stdout.on('data', d => { output += d; });
child.stderr.on('data', d => { output += d; });

setTimeout(() => {
  console.log('启动输出:\n', output.slice(-1000));
  child.kill();
}, 20000);
