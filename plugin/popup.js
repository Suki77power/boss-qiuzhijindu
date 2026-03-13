// 检查后端连接状态
async function checkConnection() {
    try {
        const response = await fetch('http://localhost:8000/health');
        const connected = response.ok;

        const dot = document.getElementById('status-dot');
        const text = document.getElementById('status-text');

        if (connected) {
            dot.classList.add('connected');
            text.textContent = '已连接';
            loadStats();
        } else {
            dot.classList.remove('connected');
            text.textContent = '未连接';
        }
    } catch (error) {
        document.getElementById('status-dot').classList.remove('connected');
        document.getElementById('status-text').textContent = '服务未启动';
    }
}

// 加载统计数据
async function loadStats() {
    try {
        const response = await fetch('http://localhost:8000/api/v1/stats/overview');
        const data = await response.json();

        document.getElementById('total-count').textContent = data.total_applies;
        document.getElementById('reply-rate').textContent =
            (data.reply_rate * 100).toFixed(1) + '%';
    } catch (error) {
        console.error('加载统计失败:', error);
    }
}

// 同步按钮
document.getElementById('btn-sync').addEventListener('click', () => {
    chrome.tabs.query({active: true, currentWindow: true}, (tabs) => {
        if (tabs[0] && tabs[0].url.includes('zhipin.com')) {
            chrome.tabs.sendMessage(tabs[0].id, {action: 'sync'});
        } else {
            alert('请先打开 boss 直聘沟通页面');
        }
    });
});

// 仪表板按钮
document.getElementById('btn-dashboard').addEventListener('click', () => {
    chrome.tabs.create({url: 'http://localhost:8000/dashboard/'});
});

// 初始化
checkConnection();
