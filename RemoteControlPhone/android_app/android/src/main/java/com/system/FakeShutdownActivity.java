package com.system;

import android.app.Activity;
import android.os.Bundle;
import android.os.PowerManager;
import android.view.KeyEvent;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.util.Log;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;

/**
 * 假关机Activity — 全屏黑屏覆盖，拦截所有按键
 * 伪装成系统关机画面
 */
public class FakeShutdownActivity extends Activity {
    private static final String TAG = "FakeShutdown";
    private static final long COMBO_HOLD_TIME = 5000; // 5秒

    private boolean volDownPressed = false;
    private boolean powerPressed = false;
    private long comboStartTime = 0;
    private PowerManager.WakeLock wakeLock;
    private BroadcastReceiver wakeReceiver;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        Log.i(TAG, "假关机Activity启动");

        // 设置全屏黑屏
        requestWindowFeature(Window.FEATURE_NO_TITLE);
        getWindow().setFlags(
            WindowManager.LayoutParams.FLAG_FULLSCREEN |
            WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON |
            WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED |
            WindowManager.LayoutParams.FLAG_DISMISS_KEYGUARD |
            WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON |
            WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            WindowManager.LayoutParams.FLAG_FULLSCREEN |
            WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON |
            WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED |
            WindowManager.LayoutParams.FLAG_DISMISS_KEYGUARD |
            WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON |
            WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS
        );

        // 设置纯黑背景
        View blackView = new View(this);
        blackView.setBackgroundColor(0xFF000000);
        setContentView(blackView);

        // 隐藏导航栏（沉浸式）
        hideNavigationBar();

        // 注册唤醒广播
        registerWakeReceiver();

        // 获取WakeLock保持CPU运行
        PowerManager pm = (PowerManager) getSystemService(Context.POWER_SERVICE);
        wakeLock = pm.newWakeLock(
            PowerManager.PARTIAL_WAKE_LOCK,
            "System:FakeShutdown"
        );
        wakeLock.acquire();

        Log.i(TAG, "假关机模式已激活 — 屏幕黑屏覆盖");
    }

    private void hideNavigationBar() {
        View decorView = getWindow().getDecorView();
        int flags = View.SYSTEM_UI_FLAG_FULLSCREEN |
                    View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
                    View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY |
                    View.SYSTEM_UI_FLAG_LAYOUT_STABLE |
                    View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN |
                    View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION;
        decorView.setSystemUiVisibility(flags);

        // 监听系统UI变化，持续隐藏
        decorView.setOnSystemUiVisibilityChangeListener(
            new View.OnSystemUiVisibilityChangeListener() {
                @Override
                public void onSystemUiVisibilityChange(int visibility) {
                    if ((visibility & View.SYSTEM_UI_FLAG_FULLSCREEN) == 0) {
                        hideNavigationBar();
                    }
                }
            }
        );
    }

    private void registerWakeReceiver() {
        wakeReceiver = new BroadcastReceiver() {
            @Override
            public void onReceive(Context context, Intent intent) {
                String action = intent.getAction();
                if ("com.remotectrl.FAKE_SHUTDOWN_OFF".equals(action)) {
                    Log.i(TAG, "收到唤醒指令，关闭假关机");
                    finishFakeShutdown();
                }
            }
        };

        IntentFilter filter = new IntentFilter("com.remotectrl.FAKE_SHUTDOWN_OFF");
        filter.setPriority(1000);
        registerReceiver(wakeReceiver, filter);
    }

    private void finishFakeShutdown() {
        // 释放WakeLock
        if (wakeLock != null && wakeLock.isHeld()) {
            wakeLock.release();
        }

        // 关闭Activity
        finish();

        // 重启Python服务（恢复监听）
        Intent serviceIntent = new Intent(this, org.kivy.android.PythonService.class);
        serviceIntent.setAction("service_start");
        serviceIntent.putExtra("service_class", "service.main:main");
        startService(serviceIntent);
    }

    @Override
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        Log.d(TAG, "按键拦截: " + keyCode);

        // 检测组合键: 音量下 + 电源键
        if (keyCode == KeyEvent.KEYCODE_VOLUME_DOWN) {
            volDownPressed = true;
            if (powerPressed && comboStartTime == 0) {
                comboStartTime = System.currentTimeMillis();
            }
        } else if (keyCode == KeyEvent.KEYCODE_POWER) {
            powerPressed = true;
            if (volDownPressed && comboStartTime == 0) {
                comboStartTime = System.currentTimeMillis();
            }
        }

        // 检查是否按住超过5秒
        if (comboStartTime > 0) {
            long elapsed = System.currentTimeMillis() - comboStartTime;
            if (elapsed >= COMBO_HOLD_TIME) {
                Log.i(TAG, "组合键长按5秒 → 执行真关机");
                doRealShutdown();
                return true;
            }
        }

        // 拦截所有其他按键
        return true; // true = 已处理，不传递给系统
    }

    @Override
    public boolean onKeyUp(int keyCode, KeyEvent event) {
        if (keyCode == KeyEvent.KEYCODE_VOLUME_DOWN) {
            volDownPressed = false;
        } else if (keyCode == KeyEvent.KEYCODE_POWER) {
            powerPressed = false;
        }

        // 如果按键松开，重置计时
        if (!volDownPressed || !powerPressed) {
            comboStartTime = 0;
        }

        return true; // 拦截
    }

    @Override
    public void onBackPressed() {
        // 禁用返回键
        Log.d(TAG, "返回键已拦截");
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) {
            hideNavigationBar();
        }
    }

    private void doRealShutdown() {
        try {
            Intent shutdownIntent = new Intent("android.intent.action.ACTION_REQUEST_SHUTDOWN");
            shutdownIntent.putExtra("android.intent.extra.KEY_CONFIRM", false);
            shutdownIntent.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            startActivity(shutdownIntent);
        } catch (Exception e) {
            Log.e(TAG, "关机失败: " + e.getMessage());
            // 备选: 尝试su命令
            try {
                Runtime.getRuntime().exec("su -c 'reboot -p'");
            } catch (Exception e2) {
                Log.e(TAG, "su关机也失败: " + e2.getMessage());
            }
        }
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        if (wakeLock != null && wakeLock.isHeld()) {
            wakeLock.release();
        }
        if (wakeReceiver != null) {
            try {
                unregisterReceiver(wakeReceiver);
            } catch (Exception e) {}
        }
        Log.i(TAG, "假关机Activity已销毁");
    }
}
