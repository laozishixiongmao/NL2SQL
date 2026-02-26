<template>
  <div class="finetune-page">
    <h2>模型微调管理</h2>
    
    <el-card class="finetune-controls">
      <template #header>
        <div class="card-header">
          <span>微调配置</span>
        </div>
      </template>
      
      <div class="finetune-config">
        <div class="config-row">
          <label>基础模型:</label>
          <el-select v-model="baseModel" placeholder="选择基础模型">
            <el-option label="qwen2.5-coder:3b" value="qwen2.5-coder:3b"></el-option>
            <el-option label="qwen2.5-coder:1.5b" value="qwen2.5-coder:1.5b"></el-option>
            <el-option label="llama3:8b" value="llama3:8b"></el-option>
          </el-select>
        </div>
        
        <div class="config-row">
          <label>新模型名称:</label>
          <el-input 
            v-model="newModelName" 
            placeholder="输入新模型名称，如: nl2sql-finetuned"
            style="width: 200px;"
          />
        </div>
        
        <div class="config-row">
          <label>训练轮数:</label>
          <el-input-number 
            v-model="epochs" 
            :min="1" 
            :max="100" 
            :step="1"
            style="width: 120px;"
          />
        </div>
        
        <div class="config-row">
          <label>学习率:</label>
          <el-input-number 
            v-model="learningRate" 
            :min="0.0001" 
            :max="0.1" 
            :step="0.0001"
            :precision="4"
            style="width: 120px;"
          />
        </div>
      </div>
    </el-card>
    
    <el-card class="dataset-management">
      <template #header>
        <div class="card-header">
          <span>数据集管理</span>
        </div>
      </template>
      
      <div class="dataset-info">
        <div class="dataset-stats">
          <div class="stat-item">
            <span class="stat-label">训练集大小:</span>
            <span class="stat-value">{{ trainDatasetSize }}</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">测试集大小:</span>
            <span class="stat-value">{{ testDatasetSize }}</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">数据格式:</span>
            <span class="stat-value">JSONL</span>
          </div>
        </div>
        
        <div class="dataset-actions">
          <el-button 
            type="primary" 
            @click="refreshDatasetStats"
            :loading="refreshingStats"
          >
            刷新统计
          </el-button>
          <el-button @click="viewTrainingData">查看训练数据</el-button>
          <el-button @click="viewTestData">查看测试数据</el-button>
        </div>
      </div>
    </el-card>
    
    <el-card class="finetune-process">
      <template #header>
        <div class="card-header">
          <span>微调过程</span>
        </div>
      </template>
      
      <div class="process-controls">
        <el-button 
          type="primary" 
          @click="startFinetuning"
          :loading="finetuning"
          :disabled="finetuning"
        >
          {{ finetuning ? '微调中...' : '开始微调' }}
        </el-button>
        <el-button 
          @click="stopFinetuning" 
          :disabled="!finetuning"
        >
          停止微调
        </el-button>
        <el-button @click="loadExistingModel">加载现有模型</el-button>
      </div>
      
      <div v-if="finetuningProgress" class="progress-info">
        <el-progress 
          :percentage="finetuningProgress.percentage" 
          :status="finetuningProgress.status"
        />
        <div class="progress-details">
          <p>阶段: {{ finetuningProgress.phase }}</p>
          <p>进度: {{ finetuningProgress.current }} / {{ finetuningProgress.total }}</p>
          <p>状态: {{ finetuningProgress.status }}</p>
        </div>
      </div>
      
      <div v-if="finetuningLog" class="finetuning-log">
        <h4>微调日志:</h4>
        <pre class="log-content">{{ finetuningLog }}</pre>
      </div>
    </el-card>
    
    <el-card class="evaluation-results">
      <template #header>
        <div class="card-header">
          <span>模型评估结果</span>
        </div>
      </template>
      
      <div class="evaluation-metrics">
        <div class="metric-item">
          <span class="metric-label">准确率:</span>
          <span class="metric-value">{{ evaluationMetrics.accuracy }}%</span>
        </div>
        <div class="metric-item">
          <span class="metric-label">精确率:</span>
          <span class="metric-value">{{ evaluationMetrics.precision }}%</span>
        </div>
        <div class="metric-item">
          <span class="metric-label">召回率:</span>
          <span class="metric-value">{{ evaluationMetrics.recall }}%</span>
        </div>
        <div class="metric-item">
          <span class="metric-label">F1分数:</span>
          <span class="metric-value">{{ evaluationMetrics.f1_score }}%</span>
        </div>
      </div>
      
      <div class="evaluation-actions">
        <el-button @click="evaluateModel">评估模型性能</el-button>
        <el-button @click="compareModels">模型对比</el-button>
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

export default {
  name: 'FinetunePage',
  setup() {
    // 微调配置
    const baseModel = ref('qwen2.5-coder:3b')
    const newModelName = ref('nl2sql-finetuned')
    const epochs = ref(10)
    const learningRate = ref(0.001)
    
    // 数据集信息
    const trainDatasetSize = ref(0)
    const testDatasetSize = ref(0)
    const refreshingStats = ref(false)
    
    // 微调过程
    const finetuning = ref(false)
    const finetuningProgress = ref(null)
    const finetuningLog = ref('')
    
    // 评估结果
    const evaluationMetrics = ref({
      accuracy: 0,
      precision: 0,
      recall: 0,
      f1_score: 0
    })
    
    // API基础URL
    const API_BASE = 'http://localhost:5000/api'
    
    // 获取数据集统计信息
    const refreshDatasetStats = async () => {
      refreshingStats.value = true
      try {
        const response = await axios.get(`${API_BASE}/dataset/stats`)
        trainDatasetSize.value = response.data.train_size
        testDatasetSize.value = response.data.test_size
        ElMessage.success('数据集统计已刷新')
      } catch (error) {
        console.error('获取数据集统计失败:', error)
        ElMessage.error('获取数据集统计失败: ' + (error.response?.data?.error || error.message))
      } finally {
        refreshingStats.value = false
      }
    }
    
    // 开始微调
    const startFinetuning = async () => {
      if (!newModelName.value.trim()) {
        ElMessage.warning('请输入新模型名称')
        return
      }
      
      try {
        const response = await axios.post(`${API_BASE}/finetune/start`, {
          base_model: baseModel.value,
          new_model_name: newModelName.value,
          epochs: epochs.value,
          learning_rate: learningRate.value
        })
        
        if (response.data.success) {
          ElMessage.success('微调任务已启动')
          // 开始轮询微调状态
          pollFinetuneStatus(response.data.task_id)
        } else {
          ElMessage.error('微调启动失败: ' + response.data.message)
        }
      } catch (error) {
        console.error('启动微调失败:', error)
        ElMessage.error('启动微调失败: ' + (error.response?.data?.error || error.message))
      }
    }
    
    // 轮询微调状态
    const pollFinetuneStatus = async (taskId) => {
      finetuning.value = true
      finetuningLog.value = ''
      
      while (finetuning.value) {
        try {
          const response = await axios.get(`${API_BASE}/finetune/status`)
          const status = response.data
          
          if (status.is_running) {
            finetuningProgress.value = {
              percentage: status.progress,
              phase: status.current_phase,
              current: status.progress,
              total: 100,
              status: 'process'
            }
          } else {
            // 微调完成
            finetuningProgress.value = {
              percentage: 100,
              phase: '完成',
              current: 100,
              total: 100,
              status: 'success'
            }
            ElMessage.success('模型微调完成！')
            finetuning.value = false
            break
          }
          
          // 添加日志信息
          finetuningLog.value += `[${new Date().toLocaleTimeString()}] ${status.current_phase} - ${status.progress}%\n`
          
          // 等待一段时间再查询
          await new Promise(resolve => setTimeout(resolve, 2000))
        } catch (error) {
          console.error('获取微调状态失败:', error)
          finetuning.value = false
          ElMessage.error('获取微调状态失败')
          break
        }
      }
    }
    
    // 停止微调
    const stopFinetuning = async () => {
      try {
        const response = await axios.post(`${API_BASE}/finetune/stop`)
        if (response.data.success) {
          finetuning.value = false
          finetuningProgress.value = null
          ElMessage.info('微调已停止')
        } else {
          ElMessage.error('停止微调失败: ' + response.data.message)
        }
      } catch (error) {
        console.error('停止微调失败:', error)
        ElMessage.error('停止微调失败: ' + (error.response?.data?.error || error.message))
      }
    }
    
    // 评估模型
    const evaluateModel = async () => {
      try {
        const response = await axios.post(`${API_BASE}/evaluate`, {
          model_name: newModelName.value
        })
        
        if (response.data.success) {
          evaluationMetrics.value = response.data.metrics
          ElMessage.success('模型评估完成')
        } else {
          ElMessage.error('模型评估失败: ' + response.data.details)
        }
      } catch (error) {
        console.error('模型评估失败:', error)
        ElMessage.error('模型评估失败: ' + (error.response?.data?.error || error.message))
      }
    }
    
    // 查看训练数据
    const viewTrainingData = () => {
      window.open('/#/test', '_blank') // 跳转到测试页面查看数据
      ElMessage.info('正在跳转到测试页面查看训练数据')
    }
    
    // 查看测试数据
    const viewTestData = () => {
      window.open('/#/test', '_blank') // 跳转到测试页面查看数据
      ElMessage.info('正在跳转到测试页面查看测试数据')
    }
    
    // 加载现有模型
    const loadExistingModel = async () => {
      try {
        // 这里可以实现加载特定模型的逻辑
        ElMessage.info('加载现有模型功能已激活')
      } catch (error) {
        console.error('加载模型失败:', error)
        ElMessage.error('加载模型失败: ' + (error.response?.data?.error || error.message))
      }
    }
    
    // 模型对比
    const compareModels = () => {
      ElMessage.info('模型对比功能即将推出')
    }
    
    onMounted(() => {
      refreshDatasetStats()
    })
    
    return {
      baseModel,
      newModelName,
      epochs,
      learningRate,
      trainDatasetSize,
      testDatasetSize,
      refreshingStats,
      finetuning,
      finetuningProgress,
      finetuningLog,
      evaluationMetrics,
      refreshDatasetStats,
      startFinetuning,
      stopFinetuning,
      evaluateModel,
      viewTrainingData,
      viewTestData,
      loadExistingModel,
      compareModels
    }
  }
}
</script>

<style scoped>
.finetune-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.finetune-controls, .dataset-management, .finetune-process, .evaluation-results {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.finetune-config {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.config-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.config-row label {
  width: 100px;
  font-weight: bold;
}

.dataset-info {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.dataset-stats {
  display: flex;
  gap: 20px;
  flex-wrap: wrap;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 10px;
  background: #f5f5f5;
  border-radius: 4px;
  min-width: 120px;
}

.stat-label {
  font-size: 12px;
  color: #666;
  margin-bottom: 5px;
}

.stat-value {
  font-weight: bold;
  color: #333;
}

.dataset-actions {
  display: flex;
  gap: 10px;
}

.process-controls {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.progress-info {
  margin-bottom: 20px;
}

.progress-details {
  margin-top: 10px;
}

.progress-details p {
  margin: 5px 0;
  font-size: 14px;
}

.finetuning-log {
  margin-top: 15px;
}

.log-content {
  background: #f5f5f5;
  padding: 10px;
  border-radius: 4px;
  max-height: 200px;
  overflow-y: auto;
  font-family: 'Courier New', monospace;
  font-size: 12px;
  white-space: pre-wrap;
}

.evaluation-metrics {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 15px;
  margin-bottom: 20px;
}

.metric-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 10px;
  background: #e8f4fd;
  border-radius: 4px;
}

.metric-label {
  font-size: 12px;
  color: #666;
  margin-bottom: 5px;
}

.metric-value {
  font-weight: bold;
  color: #2196f3;
  font-size: 18px;
}

.evaluation-actions {
  display: flex;
  gap: 10px;
}
</style>