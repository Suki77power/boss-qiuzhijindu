/**
 * 内容脚本
 * 在 boss 直聘页面运行，监听数据变化并发送到后端
 */

(function() {
    'use strict';

    // 防止重复初始化
    if (window.bossZhipinAnalyzerInitialized) {
        return;
    }
    window.bossZhipinAnalyzerInitialized = true;

    console.log('[BossZhipin Analyzer] 插件已加载');

    let isSyncing = false;
    let lastSyncTime = 0;

    /**
     * 同步数据到后端
     */
    async function syncData(source = 'auto') {
        // 防止并发同步（最短间隔 3 秒）
        const now = Date.now();
        if (isSyncing || (now - lastSyncTime) < 3000) {
            return;
        }
        isSyncing = true;
        lastSyncTime = now;

        try {
            const isHealthy = await APIClient.checkHealth();
            if (!isHealthy) {
                console.warn('[BossZhipin Analyzer] 后端服务未启动');
                return;
            }

            // 优先从右侧详情提取（如果用户正在查看某个职位）
            const applies = Extractor.extractChatList();
            console.log(`[BossZhipin Analyzer] ${source} 提取到 ${applies.length} 条记录`);

            if (applies.length === 0) {
                return;
            }

            // 发送到后端
            const results = await APIClient.sendApplies(applies);
            console.log(`[BossZhipin Analyzer] 成功同步 ${results.length} 条记录`);

            if (results.length > 0) {
                showNotification(`已同步 ${results.length} 条投递记录`);
            }

        } catch (error) {
            console.error('[BossZhipin Analyzer] 同步失败:', error);
        } finally {
            setTimeout(() => {
                isSyncing = false;
            }, 1000);
        }
    }

    /**
     * 显示通知
     */
    function showNotification(message) {
        let notif = document.getElementById('boss-analyzer-notif');

        if (!notif) {
            notif = document.createElement('div');
            notif.id = 'boss-analyzer-notif';
            notif.style.cssText = `
                position: fixed;
                top: 20px;
                right: 20px;
                background: #00b578;
                color: white;
                padding: 12px 20px;
                border-radius: 8px;
                font-size: 14px;
                z-index: 999999;
                box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            `;
            document.body.appendChild(notif);
        }

        notif.textContent = message;
        notif.style.opacity = '1';

        setTimeout(() => {
            notif.style.opacity = '0';
        }, 3000);
    }

    /**
     * 监听点击事件（当用户点击左侧列表项时）
     */
    function setupClickListener() {
        const chatList = document.querySelector('.user-list, .chat-list, .friend-list');
        if (!chatList) {
            console.log('[BossZhipin Analyzer] 未找到聊天列表');
            return;
        }

        chatList.addEventListener('click', (e) => {
            // 延迟等待右侧详情加载
            setTimeout(() => {
                syncData('click');
            }, 1000);
        });

        console.log('[BossZhipin Analyzer] 已设置点击监听');
    }

    /**
     * 初始化
     */
    function init() {
        console.log('[BossZhipin Analyzer] 初始化...');

        // 延迟 2 秒等页面完全加载
        setTimeout(() => {
            syncData('init');
            setupClickListener();
        }, 2000);

        console.log('[BossZhipin Analyzer] 初始化完成');
    }

    // 页面加载完成后初始化
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    // 监听来自 popup 的消息
    chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
        if (request.action === 'sync') {
            syncData('manual').then(() => {
                sendResponse({success: true});
            });
            return true;
        }
    });
})();
