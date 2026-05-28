<template>
  <div class="login-page">
    <!-- UnicornStudio animation container -->
    <div style="position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 0; pointer-events: none; overflow: hidden;" data-us-project="gdNgidi3fgWccj5ne0rn"></div>

    <!-- Top-left slogan -->
    <div class="slogan-area">
      <h1 class="slogan-title">让每一条视频都有迹可循</h1>
      <p class="slogan-sub">连接数据与创意，发掘短视频背后的无限可能。</p>
    </div>

    <!-- Center glass card -->
    <div class="card-center">
      <div class="login-card">
        <h2 class="card-title">{{ isLogin ? '欢迎回来' : '创建账户' }}</h2>
        <p class="card-desc">{{ isLogin ? '登录以继续使用 Analysis' : '注册以开始数据分析之旅' }}</p>

        <form @submit.prevent="isLogin ? handleLogin() : handleRegister()" class="login-form">
          <div class="field-group">
            <label class="field-label">用户名</label>
            <input v-model="username" type="text" placeholder="输入用户名" required class="field-input" />
          </div>

          <div class="field-group" v-if="!isLogin">
            <label class="field-label">邮箱</label>
            <input v-model="email" type="email" placeholder="输入邮箱" required class="field-input" />
          </div>

          <div class="field-group" v-if="!isLogin">
            <label class="field-label">手机号</label>
            <input v-model="phone" type="text" placeholder="输入手机号" required class="field-input" />
          </div>

          <div class="field-group">
            <label class="field-label">密码</label>
            <input v-model="password" type="password" placeholder="输入密码" required class="field-input" />
          </div>

          <div class="field-group" v-if="!isLogin">
            <label class="field-label">角色</label>
            <div class="role-row">
              <button type="button" v-for="role in roles" :key="role.role"
                :class="['role-chip', { active: selectedRole === role.role }]"
                @click.stop="selectedRole = role.role">
                {{ role.display }}
              </button>
            </div>
          </div>

          <div class="form-options" v-if="isLogin">
            <label class="checkbox-label">
              <input type="checkbox" v-model="rememberMe" class="checkbox-input" />
              <span class="checkbox-mark"></span>
              <span class="checkbox-text">记住我</span>
            </label>
          </div>

          <div class="alert alert--error" v-if="errorMessage">{{ errorMessage }}</div>
          <div class="alert alert--success" v-if="successMessage">{{ successMessage }}</div>

          <button type="submit" class="submit-btn">
            {{ isLogin ? '登录' : '注册' }}
          </button>

          <div class="form-switch">
            <span class="switch-text">{{ isLogin ? '没有账户？' : '已有账户？' }}</span>
            <button type="button" @click="toggleForm" class="switch-link">{{ isLogin ? '注册' : '登录' }}</button>
          </div>
        </form>

        <div class="card-footer">&copy; 2026 Analysis. All rights reserved.</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { useUserStore } from "@/stores/userStore";
import http from "@/utils/http";

const username = ref("");
const password = ref("");
const email = ref("");
const phone = ref("");
const rememberMe = ref(false);
const isLogin = ref(true);
const errorMessage = ref("");
const successMessage = ref("");
const router = useRouter();
const userStore = useUserStore();

const roles = [
  { role: 'admin', display: '管理员', allow: ['analysis', 'predict', 'pet', 'document_management', 'users', 'dataset', 'history', 'log'] },
  { role: 'user', display: '用户', allow: ['analysis', 'predict', 'pet', 'document_management', 'users', 'dataset', 'history'] }
];
const selectedRole = ref(roles[1].role);

onMounted(() => {
  // UnicornStudio self-loading script
  !function(){var u=window.UnicornStudio;if(u&&u.init){if(document.readyState==="loading"){document.addEventListener("DOMContentLoaded",function(){u.init()})}else{u.init()}}else{window.UnicornStudio={isInitialized:!1};var i=document.createElement("script");i.src="https://cdn.jsdelivr.net/gh/hiunicornstudio/unicornstudio.js@v2.1.12/dist/unicornStudio.umd.js",i.onload=function(){if(document.readyState==="loading"){document.addEventListener("DOMContentLoaded",function(){UnicornStudio.init()})}else{UnicornStudio.init()}},(document.head||document.body).appendChild(i)}}();

  // Session check
  const sessionId = localStorage.getItem("sessionId");
  if (sessionId) {
    router.push("/home");
    return;
  }
  const savedCredentials = localStorage.getItem("userCredentials");
  if (savedCredentials) {
    const credentials = JSON.parse(savedCredentials);
    username.value = credentials.username;
    password.value = credentials.password;
    rememberMe.value = true;
  }
});


function toggleForm() {
  isLogin.value = !isLogin.value;
  errorMessage.value = "";
  successMessage.value = "";
}

async function handleRegister() {
  errorMessage.value = "";
  successMessage.value = "";
  try {
    const response = await http.post('/api/users/users/', {
      username: username.value,
      email: email.value,
      password: password.value,
      phone: phone.value,
      role: selectedRole.value
    });
    const data = response.data;
    if (data.code === 200) {
      successMessage.value = data.message || "注册成功，请登录";
      setTimeout(() => {
        isLogin.value = true;
        successMessage.value = "";
      }, 3000);
    } else {
      errorMessage.value = data.message || "注册失败";
    }
  } catch (error) {
    errorMessage.value = error.response?.data?.message || error.networkErrorMessage || error.message || "注册过程中发生错误";
  }
}

async function handleLogin() {
  errorMessage.value = "";
  successMessage.value = "";
  try {
    const response = await http.post('/api/users/users/login/', {
      username: username.value,
      password: password.value
    });
    const data = response.data;
    if (data.code === 200) {
      const userData = data.data;
      const roleConfig = roles.find(role => role.role === userData.role);
      const userPermissions = roleConfig ? roleConfig.allow : [];

      localStorage.setItem("userId", userData.user_id);
      localStorage.setItem("username", userData.username);
      localStorage.setItem("userRole", userData.role);
      localStorage.setItem("userPermissions", JSON.stringify(userPermissions));

      const sessionId = Date.now().toString();
      localStorage.setItem("sessionId", sessionId);

      userStore.setUsername(userData.username);
      userStore.setUserId(userData.user_id);
      userStore.setUserRole(userData.role);
      userStore.setUserPermissions(userPermissions);

      if (rememberMe.value) {
        const credentials = { username: username.value, password: password.value };
        localStorage.setItem("userCredentials", JSON.stringify(credentials));
      } else {
        localStorage.removeItem("userCredentials");
      }

      if (userData.role === 'admin') {
        router.push("/admin");
      } else {
        router.push("/home");
      }
    } else {
      errorMessage.value = data.message || "登录失败";
    }
  } catch (error) {
    errorMessage.value = error.response?.data?.message || error.networkErrorMessage || error.message || "登录过程中发生错误";
  }
}
</script>

<style scoped>
.login-page {
  width: 100vw;
  height: 100vh;
  position: fixed;
  inset: 0;
  background: transparent;
}

/* ===== TOP-LEFT SLOGAN ===== */
.slogan-area {
  position: absolute;
  top: 64px;
  left: 64px;
  z-index: 10;
  text-align: left;
  pointer-events: none;
  animation: fadeInUp 1s cubic-bezier(0.16, 1, 0.3, 1) both;
}

.slogan-title {
  font-family: 'Inter', 'PingFang SC', -apple-system, 'Helvetica Neue', sans-serif;
  font-size: 3rem;
  font-weight: 700;
  color: #FFFFFF;
  margin: 0;
  line-height: 1.2;
  white-space: nowrap;
  text-shadow: 0 2px 12px rgba(0,0,0,0.5);
}

.slogan-sub {
  font-family: 'Inter', 'PingFang SC', -apple-system, 'Helvetica Neue', sans-serif;
  font-size: 1.125rem;
  color: rgba(255, 255, 255, 0.7);
  margin: 16px 0 0;
  line-height: 1.6;
  text-align: left;
}

@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(30px); }
  to   { opacity: 1; transform: translateY(0); }
}

/* ===== CENTER GLASS CARD ===== */
.card-center {
  position: absolute;
  inset: 0;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: center;
  animation: cardEnter 0.8s cubic-bezier(0.16, 1, 0.3, 1) both;
  animation-delay: 0.15s;
}

.login-card {
  width: 420px;
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(40px);
  -webkit-backdrop-filter: blur(40px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 24px;
  padding: 48px 40px 36px;
  box-shadow:
    0 8px 48px rgba(0, 0, 0, 0.4),
    0 2px 12px rgba(0, 0, 0, 0.2);
}

@keyframes cardEnter {
  from { opacity: 0; transform: translateY(24px) scale(0.97); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}

.card-title {
  font-family: 'Inter', 'PingFang SC', -apple-system, 'Helvetica Neue', sans-serif;
  font-size: 1.6rem;
  font-weight: 700;
  letter-spacing: -0.03em;
  color: #FFFFFF;
  margin: 0 0 6px;
  line-height: 1.2;
}

.card-desc {
  font-family: 'Inter', 'PingFang SC', -apple-system, 'Helvetica Neue', sans-serif;
  font-size: 0.88rem;
  color: rgba(255, 255, 255, 0.55);
  margin: 0 0 36px;
  line-height: 1.5;
}

/* ===== FORM ===== */
.login-form {
  width: 100%;
}

.field-group {
  margin-bottom: 18px;
  position: relative;
}

.field-label {
  display: block;
  font-family: 'Inter', 'PingFang SC', -apple-system, 'Helvetica Neue', sans-serif;
  font-size: 0.76rem;
  font-weight: 500;
  color: rgba(255, 255, 255, 0.5);
  margin-bottom: 6px;
  letter-spacing: 0.01em;
}

/* Ghost style input — transparent bg, faint border */
.field-input {
  width: 100%;
  padding: 13px 16px;
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 16px;
  font-family: 'Inter', 'PingFang SC', -apple-system, 'Helvetica Neue', sans-serif;
  font-size: 0.88rem;
  color: #FFFFFF;
  outline: none;
  transition: all 0.25s cubic-bezier(0.32, 0.94, 0.6, 1);
  box-sizing: border-box;
}

.field-input:focus {
  border-color: rgba(59, 130, 246, 0.5);
  background: rgba(255, 255, 255, 0.04);
}

.field-input::placeholder {
  color: rgba(255, 255, 255, 0.2);
  font-size: 0.84rem;
}

/* ===== ROLE CHIPS ===== */
.role-row {
  display: flex;
  gap: 8px;
  margin-top: 4px;
}

.role-chip {
  flex: 1;
  padding: 10px 12px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 12px;
  font-family: 'Inter', 'PingFang SC', -apple-system, 'Helvetica Neue', sans-serif;
  font-size: 0.82rem;
  font-weight: 500;
  color: rgba(255, 255, 255, 0.45);
  cursor: pointer;
  transition: all 0.25s ease;
  text-align: center;
}

.role-chip:hover {
  color: #FFFFFF;
  background: rgba(255, 255, 255, 0.08);
}

.role-chip.active {
  border-color: #3B82F6;
  background: rgba(59, 130, 246, 0.1);
  color: #60A5FA;
}

/* ===== OPTIONS ===== */
.form-options {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  user-select: none;
}

.checkbox-input {
  display: none;
}

.checkbox-mark {
  width: 15px;
  height: 15px;
  border-radius: 4px;
  border: 1.5px solid rgba(255, 255, 255, 0.2);
  background: rgba(255, 255, 255, 0.04);
  position: relative;
  transition: all 0.25s ease;
  flex-shrink: 0;
}

.checkbox-input:checked + .checkbox-mark {
  background: #3B82F6;
  border-color: #3B82F6;
}

.checkbox-input:checked + .checkbox-mark::after {
  content: '';
  position: absolute;
  left: 3.5px;
  top: 1px;
  width: 5px;
  height: 8px;
  border: solid #fff;
  border-width: 0 2px 2px 0;
  transform: rotate(45deg);
}

.checkbox-text {
  font-family: 'Inter', 'PingFang SC', -apple-system, 'Helvetica Neue', sans-serif;
  font-size: 0.82rem;
  color: rgba(255, 255, 255, 0.5);
}

/* ===== ALERTS ===== */
.alert {
  width: 100%;
  padding: 10px 14px;
  border-radius: 12px;
  margin-bottom: 16px;
  font-family: 'Inter', 'PingFang SC', -apple-system, 'Helvetica Neue', sans-serif;
  font-size: 0.82rem;
  text-align: center;
  line-height: 1.4;
  box-sizing: border-box;
}

.alert--error {
  background: rgba(255, 69, 58, 0.08);
  color: #FF453A;
  border: 1px solid rgba(255, 69, 58, 0.12);
}

.alert--success {
  background: rgba(48, 209, 88, 0.08);
  color: #30D158;
  border: 1px solid rgba(48, 209, 88, 0.12);
}

/* ===== SUBMIT BUTTON ===== */
.submit-btn {
  width: 100%;
  padding: 14px;
  background: #2563EB;
  color: #FFFFFF;
  border: none;
  border-radius: 16px;
  font-family: 'Inter', 'PingFang SC', -apple-system, 'Helvetica Neue', sans-serif;
  font-size: 0.92rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-bottom: 20px;
}

.submit-btn:hover {
  background: #3B82F6;
  transform: translateY(-1px);
}

.submit-btn:active {
  transform: translateY(0);
}

/* ===== SWITCH ===== */
.form-switch {
  text-align: center;
  font-family: 'Inter', 'PingFang SC', -apple-system, 'Helvetica Neue', sans-serif;
  font-size: 0.84rem;
}

.switch-text {
  color: rgba(255, 255, 255, 0.45);
}

.switch-link {
  color: #60A5FA;
  font-weight: 500;
  margin-left: 4px;
  cursor: pointer;
  background: none;
  border: none;
  font-family: inherit;
  font-size: inherit;
  transition: opacity 0.2s ease;
}

.switch-link:hover {
  opacity: 0.75;
}

/* ===== FOOTER ===== */
.card-footer {
  text-align: center;
  margin-top: 36px;
  font-family: 'Inter', 'PingFang SC', -apple-system, 'Helvetica Neue', sans-serif;
  font-size: 0.72rem;
  color: rgba(255, 255, 255, 0.25);
  letter-spacing: 0.02em;
}

/* ===== RESPONSIVE ===== */
@media (max-width: 900px) {
  .slogan-area {
    top: 32px;
    left: 32px;
  }
  .slogan-title {
    font-size: 2.25rem;
  }
  .login-card {
    width: 380px;
    padding: 40px 32px 32px;
  }
}

@media (max-width: 640px) {
  .slogan-area {
    top: 24px;
    left: 24px;
  }
  .slogan-title {
    font-size: 1.5rem;
  }
  .slogan-sub {
    font-size: 0.95rem;
  }
  .login-card {
    width: calc(100% - 32px);
    max-width: 400px;
    padding: 32px 24px 28px;
    border-radius: 20px;
  }
}
</style>
