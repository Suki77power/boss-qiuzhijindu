/**
 * 内容脚本
 * 在 boss 直聘页面运行，监听数据变化并发送到后端
 */

(function() {
    'use strict';

    console.log('[BossZhipin Analyzer] 插件已加载');

    let lastData = null;
    let syncInterval = null;

    /**
     * 同步数据到后端
     */
    async function syncData() {
        try {
            // 检查后端是否可用
            const isHealthy = await APIClient.checkHealth();
            if (!isHealthy) {
                console.warn('[BossZhipin Analyzer] 后端服务未启动');
                return;
            }

            // 提取数据
            const applies = Extractor.extractChatList();

            if (applies.length === 0) {
                return;
            }

            // 检查数据是否有变化
            const currentData = JSON.stringify(applies);
            if (currentData === lastData) {
                return; // 数据未变化
            }

            console.log(`[BossZhipin Analyzer] 发现 ${applies.length} 条投递记录`);

            // 发送到后端
            const results = await APIClient.sendApplies(applies);
            console.log(`[BossZhipin Analyzer] 成功同步 ${results.length} 条记录`);

            // 更新最后数据
            lastData = currentData;

            // 显示提示
            showNotification(`已同步 ${results.length} 条投递记录`);

        } catch (error) {
            console.error('[BossZhipin Analyzer] 同步失败:', error);
        }
    }

    /**
     * 显示通知
     */
    function showNotification(message) {
        // 检查是否已有通知元素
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
                transition: opacity 0.3s;
            `;
            document.body.appendChild(notif);
        }

        notif.textContent = message;
        notif.style.opacity = '1';

        // 3秒后隐藏
        setTimeout(() => {
            notif.style.opacity = '0';
        }, 3000);
    }

    /**
     * 初始化
     */
    function init() {
        console.log('[BossZhipin Analyzer] 初始化...');

        // 立即同步一次
        syncData();

        // 定期同步（每30秒）
        syncInterval = setInterval(syncData, 30000);

        // 监听页面变化（使用 MutationObserver）
        const observer = new MutationObserver((mutations) => {
            // 检查是否有新的聊天项
            const hasNewItems = mutations.some(mutation => {
                return Array.from(mutation.addedNodes).some(node => {
                    return node.classList && node.classList.contains('chat-item');
                });
            });

            if (hasNewItems) {
                console.log('[BossZhipin Analyzer] 检测到新数据，准备同步');
                // 延迟同步，等待数据渲染完成
                setTimeout(syncData, 1000);
            }
        });

        observer.observe(document.body, {
            childList: true,
            subtree: true
        });

        console.log('[BossZhipin Analyzer] 初始化完成');
    }

    // 页面加载完成后初始化
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    // 页面卸载时清理
    window.addEventListener('beforeunload', () => {
        if (syncInterval) {
            clearInterval(syncInterval);
        }
    });

    // 监听来自 popup 的消息
    chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
        if (request.action === 'sync') {
            syncData().then(() => {
                sendResponse({success: true});
            });
            return true; // 保持消息通道开放
        }
    });
})();
