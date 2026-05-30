<template>
  <router-view />
</template>

<style>
:root {
  --primary: #6c5ce7;
  --primary-light: #a29bfe;
  --primary-dark: #5a4bd1;
  --accent: #00cec9;
  --danger: #ff6b6b;
  --warning: #feca57;
  --success: #55efc4;
  --info: #74b9ff;
  --bg: #f8f9ff;
  --bg-card: #ffffff;
  --text: #2d3436;
  --text-secondary: #636e72;
  --text-muted: #b2bec3;
  --border: #eef0f7;
  --shadow-sm: 0 2px 8px rgba(108,92,231,0.06);
  --shadow: 0 4px 20px rgba(108,92,231,0.08);
  --shadow-lg: 0 12px 40px rgba(108,92,231,0.12);
  --radius: 14px;
  --radius-sm: 10px;
  --radius-xs: 6px;
  --transition: 0.25s cubic-bezier(0.4,0,0.2,1);
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body, #app {
  height: 100%;
  font-family: "Inter", "Microsoft YaHei", "PingFang SC", -apple-system, sans-serif;
  background: var(--bg);
  color: var(--text);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* Scrollbar */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #d0d5dd; border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: #b0b5bd; }

/* Element Plus overrides */
.el-card {
  border-radius: var(--radius) !important;
  border: none !important;
  box-shadow: var(--shadow-sm) !important;
  transition: box-shadow var(--transition);
}
.el-card:hover { box-shadow: var(--shadow) !important; }

.el-button--primary {
  --el-button-bg-color: var(--primary);
  --el-button-border-color: var(--primary);
  --el-button-hover-bg-color: var(--primary-dark);
  --el-button-hover-border-color: var(--primary-dark);
  --el-button-active-bg-color: var(--primary-dark);
  border-radius: var(--radius-xs) !important;
  font-weight: 500;
}

.el-button {
  border-radius: var(--radius-xs) !important;
  transition: all var(--transition);
}

.el-input .el-input__wrapper,
.el-select .el-select__wrapper,
.el-date-picker .el-input__wrapper,
.el-input-number .el-input__wrapper {
  border-radius: var(--radius-xs) !important;
  box-shadow: 0 0 0 1px var(--border) !important;
  transition: all var(--transition);
}
.el-input .el-input__wrapper:hover,
.el-select .el-select__wrapper:hover {
  box-shadow: 0 0 0 1px var(--primary-light) !important;
}

.el-tag {
  border-radius: 5px !important;
  font-weight: 500;
}

.el-dialog {
  border-radius: 16px !important;
}
.el-dialog .el-dialog__header {
  border-bottom: 1px solid var(--border);
  padding: 20px 24px;
  margin-right: 0;
}
.el-dialog .el-dialog__body { padding: 24px; }
.el-dialog .el-dialog__footer { padding: 16px 24px; border-top: 1px solid var(--border); }

.el-message { border-radius: var(--radius-sm) !important; }

.el-badge__content {
  background: var(--danger) !important;
  border: 2px solid #fff;
}
</style>
