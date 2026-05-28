import { fileURLToPath, URL } from 'node:url'
import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

// https://vite.dev/config/
export default defineConfig(({ mode }) => {
  // 加载环境变量
  const env = loadEnv(mode, process.cwd())
  
  return {
    plugins: [
      vue(),
      vueDevTools(),
    ],
    resolve: {
      alias: {
        '@': fileURLToPath(new URL('./src', import.meta.url))
      },
    },
    server: {
      // 开发服务器主机，默认为 'localhost'
      host: '0.0.0.0', // 设置为 '0.0.0.0' 允许外部访问

      // 开发服务器端口，默认为 12341
      port: 12341,

      // 是否自动打开浏览器
      open: true, // 启动时自动打开默认浏览器

      // 是否启用 HTTPS
      https: false, // 可设置为 true 或 { key, cert } 提供自定义证书

      // 代理配置，用于处理跨域请求
      proxy: {
        '/api': {
          target: "http://127.0.0.1:12340", // 使用加载的环境变量
          changeOrigin: true, // 修改请求头中的 origin
          secure: false, // 接受无效证书
          ws: true, // 支持websocket
          headers: {
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'GET,PUT,POST,DELETE,OPTIONS',
            'Access-Control-Allow-Headers': 'Content-Type, Authorization, X-Session-ID',
          },
          configure: (proxy, options) => {
            // 添加代理事件处理器
            proxy.on('error', (err, req, res) => {
              console.log('proxy error', err);
            });
            proxy.on('proxyReq', (proxyReq, req, res) => {
              console.log('发送请求到:', req.url);
              // 确保自定义头正确转发
              if (req.headers['x-session-id']) {
                proxyReq.setHeader('X-Session-ID', req.headers['x-session-id']);
              }
            });
            proxy.on('proxyRes', (proxyRes, req, res) => {
              console.log('收到响应:', proxyRes.statusCode, req.url);
              // 添加CORS头到响应
              proxyRes.headers['Access-Control-Allow-Origin'] = '*';
              proxyRes.headers['Access-Control-Allow-Methods'] = 'GET,PUT,POST,DELETE,OPTIONS';
              proxyRes.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization, X-Session-ID';
            });
          }
        },
      },

      // 跨域头设置
      cors: true, // 启用 CORS，允许跨域请求

      // 文件监听选项
      watch: {
        ignored: ['**/node_modules/**', '**/dist/**'], // 忽略的文件
      },
    }
  }
})
