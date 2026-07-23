package com.system;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.util.Log;

/**
 * 唤醒广播接收器 — 接收远程唤醒指令
 * 用于从假关机状态恢复
 */
public class WakeReceiver extends BroadcastReceiver {
    private static final String TAG = "SystemWakeRecv";

    @Override
    public void onReceive(Context context, Intent intent) {
        String action = intent.getAction();
        Log.i(TAG, "收到唤醒广播: " + action);

        if ("com.remotectrl.FAKE_SHUTDOWN_OFF".equals(action)) {
            // 关闭假关机Activity（如果正在运行）
            Intent finishIntent = new Intent("com.remotectrl.FAKE_SHUTDOWN_OFF");
            finishIntent.setPackage(context.getPackageName());
            context.sendBroadcast(finishIntent);

            Log.i(TAG, "已发送关闭假关机指令");
        }
    }
}
