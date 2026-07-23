# GitHub Actions 自动打包 APK — 超详细教程

> 不需要安装任何东西！不需要Linux！不需要SDK！完全免费！

## 整体流程

```
你上传代码到GitHub → GitHub的云服务器自动编译 → 你下载APK
```

整个过程约 **15-20 分钟**，全程自动化。

---

## 第一步：注册 GitHub

1. 打开 https://github.com
2. 点 **Sign up** (右上角)
3. 输入邮箱 → 设置密码 → 验证邮箱
4. 完成注册

---

## 第二步：创建仓库

1. 登录后，点右上角 **+** → **New repository**
2. 填写信息:
   - **Repository name**: `phone-controller` (随便取)
   - **Description**: Phone remote control APK
   - 选 **Public** (私有也行，但Actions有额度限制)
   - 勾选 **Add a README file**
3. 点 **Create repository**

---

## 第三步：上传项目文件

### 方式A: 网页拖拽 (最简单)

1. 在仓库页面，点 **Add file** → **Upload files**
2. 打开你电脑上的 `RemoteControlPhone` 文件夹
3. **全选所有文件和文件夹**，拖到 GitHub 网页上
4. 等待上传完成 (可能需要几分钟)
5. **Commit message** 填: `Add project files`
6. 点 **Commit changes**

### 方式B: Git 命令行 (如果你会用)

```bash
cd D:\RemoteControlPhone
git init
git add .
git commit -m "Add project files"
git remote add origin https://github.com/你的用户名/phone-controller.git
git push -u origin main
```

---

## 第四步：触发自动打包

### 方式A: 自动触发 (推荐)

上传代码后，如果仓库里有 `.github/workflows/build_apk.yml` 文件，
GitHub 会**自动开始打包**（可能需要等1-2分钟才出现）。

### 方式B: 手动触发

1. 在仓库页面，点顶部 **Actions** 标签
2. 左侧选 **Build Android APK**
3. 点 **Run workflow** → 选分支 `main` → **Run**
4. 打包开始！

---

## 第五步：等待打包完成

1. 在 **Actions** 页面可以看到进度
2. 点进去看详细日志
3. 正常情况下 **15-20 分钟** 完成
4. 看到绿色 ✓ 就是成功了

---

## 第六步：下载 APK

1. 在完成的 Action run 页面
2. 滚动到底部
3. 找到 **Artifacts** 区域
4. 点 **android-apk** 下载
5. 解压得到 `.apk` 文件

---

## 第七步：安装到手机

### 方式1: ADB 安装 (USB调试)

```cmd
adb install -r android_system_svc-debug.apk
```

### 方式2: 文件传输

1. 把 APK 传到手机 (微信文件传输/QQ/蓝牙/数据线)
2. 在手机上打开文件管理器
3. 点击 APK → 安装
4. 如果提示"不允许安装"，去设置→安全→允许未知来源

---

## ⚠️ 常见问题

### Q: Actions 没有自动开始？
- 检查 `.github/workflows/build_apk.yml` 是否正确上传
- 去 Actions 页面手动点 Run workflow

### Q: 打包失败了？
- 点进失败的 run 看日志
- 最常见原因: 网络问题导致下载SDK失败 (重试就好)
- 检查 `buildozer.spec` 是否完整

### Q: APK 下载后安装不了？
- 确保开启了"允许未知来源安装"
- 检查 Android 版本 ≥ 5.0
- 如果提示签名问题，卸载旧版本再装

### Q: GitHub Actions 收费吗？
- 免费账户每月有 **2000 分钟** 的额度
- 每次打包约 15-20 分钟
- 一个月能打包 100 次以上，个人完全够用

### Q: 不想用 GitHub？
- 可以用 Gitee (国内，更快)
- 或用 WSL (见 wsl_build_apk.py 方案2)
- 或用 Docker (见 wsl_build_apk.py 方案3)

---

## 🎯 快速检查清单

上传前确认这些文件都在:

- [x] `.github/workflows/build_apk.yml` ← **这个最重要!**
- [x] `android_app/buildozer.spec`
- [x] `android_app/service.py`
- [x] `android_app/main.py`
- [x] `android_app/AndroidManifest.xml`
- [x] `android_app/android/src/main/java/com/system/*.java`
- [x] `common/protocol.py`
- [x] `pc_client/*.py`

---

**就这么简单！上传代码 → 等20分钟 → 下载APK → 安装到手机 → 搞定！**
