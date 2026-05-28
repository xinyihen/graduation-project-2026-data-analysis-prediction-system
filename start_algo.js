// 直接启动算法服务 (端口 8510, 8511, 8512)
const cp = require('child_process');
const path = require('path');
const fs = require('fs');

const algoDir = 'c:\\Users\\86183\\project\\project\\algorithm';
const pythonExe = path.join(algoDir, '.venv', 'Scripts', 'python.exe');
const startScript = path.join(algoDir, 'start_direct.bat');

// 先尝试杀掉所有占用端口的进程
[8510, 8511, 8512].forEach(port => {
  try {
    const result = cp.execSync(`netstat -ano | findstr :${port}`, { encoding: 'utf8', timeout: 5000 });
    const lines = result.split('\n').filter(l => l.includes('LISTENING'));
    lines.forEach(line => {
      const parts = line.trim().split(/\s+/);
      const pid = parts[parts.length - 1];
      if (pid && !isNaN(pid)) {
        try {
          cp.execSync(`taskkill /PID ${pid} /F`, { encoding: 'utf8', timeout: 3000 });
          console.log(`Killed PID ${pid} on port ${port}`);
        } catch(e) {}
      }
    });
  } catch(e) {}
});

console.log('Old processes killed, starting services...');

// 1. 启动数据展示 (8510) - 后台
cp.spawn(pythonExe, [
  '-m', 'streamlit', 'run', path.join(algoDir, 'visual', 'ui_data.py'),
  '--server.port', '8510', '--server.headless', 'true', '--server.runOnSave', 'false',
  '--logger.level', 'error', '--theme.base', 'light',
  '--server.enableCORS', 'false', '--server.enableXsrfProtection', 'false',
  '--server.corsAllowedOrigins', '*'
], { cwd: algoDir, detached: true, stdio: 'ignore' }).unref();
console.log('Started ui_data.py on 8510');

// 2. 启动模型预测 (8511) - 后台
cp.spawn(pythonExe, [
  '-m', 'streamlit', 'run', path.join(algoDir, 'visual', 'ui_predict.py'),
  '--server.port', '8511', '--server.headless', 'true', '--server.runOnSave', 'false',
  '--logger.level', 'error', '--theme.base', 'light',
  '--server.enableCORS', 'false', '--server.enableXsrfProtection', 'false',
  '--server.corsAllowedOrigins', '*'
], { cwd: algoDir, detached: true, stdio: 'ignore' }).unref();
console.log('Started ui_predict.py on 8511');

// 3. 等待并测试
console.log('\nWaiting 20s for services to start...');
setTimeout(() => {
  const http = require('http');
  [8510, 8511, 8512].forEach(port => {
    try {
      const req = http.get(`http://127.0.0.1:${port}/`, (res) => {
        console.log(`Port ${port}: ${res.statusCode} OK`);
        res.resume();
      });
      req.on('error', (e) => console.log(`Port ${port}: ${e.message}`));
      req.setTimeout(3000, () => { req.destroy(); console.log(`Port ${port}: timeout`); });
    } catch(e) {
      console.log(`Port ${port}: ${e.message}`);
    }
  });
}, 20000);
