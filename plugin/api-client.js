/**
 * API 客户端
 * 负责与本地后端服务通信
 */

const APIClient = {
    BASE_URL: 'http://localhost:8765/api/v1',

    /**
     * 发送投递数据到后端
     */
    async sendApply(applyData) {
        try {
            const response = await fetch(`${this.BASE_URL}/applies`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(applyData)
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            return await response.json();
        } catch (error) {
            console.error('发送投递数据失败:', error);
            throw error;
        }
    },

    /**
     * 批量发送投递数据
     */
    async sendApplies(applyList) {
        const results = [];
        for (const apply of applyList) {
            try {
                const result = await this.sendApply(apply);
                results.push(result);
            } catch (error) {
                console.error('发送单个投递失败:', apply, error);
            }
        }
        return results;
    },

    /**
     * 获取统计数据
     */
    async getStats() {
        try {
            const response = await fetch(`${this.BASE_URL}/stats/overview`);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return await response.json();
        } catch (error) {
            console.error('获取统计失败:', error);
            throw error;
        }
    },

    /**
     * 检查后端服务是否可用
     */
    async checkHealth() {
        try {
            const response = await fetch('http://localhost:8765/health', {
                method: 'GET',
                timeout: 3000
            });
            return response.ok;
        } catch (error) {
            return false;
        }
    }
};

// 导出模块
if (typeof module !== 'undefined' && module.exports) {
    module.exports = APIClient;
}
