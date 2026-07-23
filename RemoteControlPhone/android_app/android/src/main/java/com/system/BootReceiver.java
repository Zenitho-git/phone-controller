package com.system;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.util.Log;

/**
 * 开机自启广播接收器 (Java原生)
 * 接收 BOOT_COMPLETED 广播后启动 Python 后台服务
 */
public class BootReceiver extends BroadcastReceiver {
    private static final String TAG = "SystemBootRecv";

    @Override
    public void onReceive(Context context, Intent intent) {
        String action = intent.getAction();
        Log.i(TAG, "收到系统广播: " + action);

        if (Intent.ACTION_BOOT_COMPLETED.equals(action) ||
            "android.intent.action.QUICKBOOT_POWERON".equals(action) ||
            "android.intent.action.LOCKED_BOOT_COMPLETED".equals(action)) {

            Log.i(TAG, "设备启动完成，正在启动系统服务...");

            // 启动后台服务 (PythonService)
            Intent serviceIntent = new Intent(context, org.kivy.android.PythonService.class);
            serviceIntent.setAction("service_start");
            serviceIntent.putExtra("service_class", "service.main:main");

            if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.O) {
                context.startForegroundService(serviceIntent);
            } else {
                context.startService(serviceIntent);
            }
        }
    }
}
