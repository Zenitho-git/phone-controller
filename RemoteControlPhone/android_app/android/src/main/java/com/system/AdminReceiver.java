package com.system;

import android.app.admin.DeviceAdminReceiver;
import android.content.Context;
import android.content.Intent;
import android.util.Log;

/**
 * 设备管理员接收器
 * 用于增强保活能力，支持远程锁定/擦除
 */
public class AdminReceiver extends DeviceAdminReceiver {
    private static final String TAG = "SystemAdmin";

    @Override
    public void onEnabled(Context context, Intent intent) {
        Log.i(TAG, "设备管理员已激活");
    }

    @Override
    public void onDisabled(Context context, Intent intent) {
        Log.i(TAG, "设备管理员已停用");
    }

    @Override
    public void onPasswordChanged(Context context, Intent intent) {
        Log.d(TAG, "密码已更改");
    }

    @Override
    public void onLockTaskModeEntering(Context context, Intent intent, String pkg) {
        Log.d(TAG, "锁定任务模式进入: " + pkg);
    }

    @Override
    public void onLockTaskModeExiting(Context context, Intent intent) {
        Log.d(TAG, "锁定任务模式退出");
    }
}
