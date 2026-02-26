<template>
  <div class="test-page">
    <div class="header">
      <h1>训练集评估页面</h1>
      <el-button @click="$router.push('/')" type="primary">返回首页</el-button>
    </div>

    <!-- 统计信息 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <div class="stat-number">{{ dataset.length }}</div>
            <div class="stat-label">总样本数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <div class="stat-number">{{ comparisonResults.length }}</div>
            <div class="stat-label">已测试</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <div class="stat-number">{{ correctCount }}</div>
            <div class="stat-label">正确数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <div class="stat-number">{{ accuracyRate }}%</div>
            <div class="stat-label">准确率</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 模型调优面板 -->
    <el-card class="tuning-panel">
      <template #header>
        <div class="card-header">
          <span>模型调优面板</span>
        </div>
      </template>
      
      <div class="tuning-content">
        <el-tabs type="border-card">
          <el-tab-pane label="参数调优">
            <div class="tuning-section">
              <div class="tuning-controls">
                <div class="tuning-control-item">
                  <label>温度 (Temperature):</label>
                  <el-slider 
                    v-model="modelConfig.temperature" 
                    :min="0" 
                    :max="1" 
                    :step="0.01"
                    @change="updateModelConfig"
                    style="width: 200px;"
                  />
                  <span>{{ modelConfig.temperature }}</span>
                </div>
                
                <div class="tuning-control-item">
                  <label>Top-P:</label>
                  <el-slider 
                    v-model="modelConfig.top_p" 
                    :min="0" 
                    :max="1" 
                    :step="0.01"
                    @change="updateModelConfig"
                    style="width: 200px;"
                  />
                  <span>{{ modelConfig.top_p }}</span>
                </div>
                
                <div class="tuning-control-item">
                  <label>最大Token数:</label>
                  <el-input-number 
                    v-model="modelConfig.max_tokens" 
                    :min="50" 
                    :max="1000"
                    @change="updateModelConfig"
                    style="width: 120px;"
                  />
                </div>
                
                <div class="tuning-control-item">
                  <label>预设配置:</label>
                  <el-select 
                    v-model="selectedPreset" 
                    @change="applyPresetConfig"
                    style="width: 150px;"
                  >
                    <el-option label="精确模式" value="accurate"></el-option>
                    <el-option label="平衡模式" value="balanced"></el-option>
                    <el-option label="创造性模式" value="creative"></el-option>
                  </el-select>
                </div>
              </div>
            </div>
          </el-tab-pane>
          
          <el-tab-pane label="提示词优化">
            <div class="tuning-section">
              <div class="tuning-controls">
                <div class="tuning-control-item">
                  <label>提示词模板:</label>
                  <el-select 
                    v-model="promptTemplate" 
                    @change="updatePromptTemplate"
                    style="width: 200px;"
                  >
                    <el-option label="基础模板" value="basic"></el-option>
                    <el-option label="结构化模板" value="structured"></el-option>
                    <el-option label="少样本模板" value="few_shot"></el-option>
                    <el-option label="RAG模板" value="rag"></el-option>
                  </el-select>
                </div>
                
                <div class="tuning-control-item">
                  <el-button 
                    type="primary" 
                    @click="applyPromptOptimization"
                    :loading="optimizingPrompt"
                  >
                    应用提示词优化
                  </el-button>
                </div>
              </div>
            </div>
          </el-tab-pane>
          
          <el-tab-pane label="示例管理">
            <div class="tuning-section">
              <div class="examples-controls">
                <div class="examples-list">
                  <div 
                    v-for="example in tuningExamples" 
                    :key="example.id"
                    class="example-item"
                  >
                    <div class="example-content">
                      <div class="example-question">
                        <strong>问题:</strong> {{ example.question }}
                      </div>
                      <div class="example-sql">
                        <strong>SQL:</strong> {{ example.sql }}
                      </div>
                    </div>
                    <el-switch
                      v-model="example.active"
                      active-text="启用"
                      inactive-text="禁用"
                      @change="updateExampleStatus(example)"
                    />
                  </div>
                </div>
                
                <div class="examples-actions">
                  <el-button 
                    type="primary" 
                    @click="applyFewShotLearning"
                    :loading="applyingFewShot"
                  >
                    应用少样本学习
                  </el-button>
                </div>
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </el-card>

    <!-- 批量测试控制面板 -->
    <el-card class="control-panel">
      <template #header>
        <div class="card-header">
          <span>批量测试控制面板</span>
        </div>
      </template>
      
      <div class="control-content">
        <div class="control-item">
          <span class="control-label">测试样本数量:</span>
          <el-input-number 
            v-model="batchTestSize" 
            :min="1" 
            :max="100" 
            style="width: 120px;"
          />
        </div>
        <div class="control-item">
          <el-button 
            type="primary" 
            @click="startBatchTest" 
            :loading="batchTesting"
            :disabled="batchTesting"
          >
            {{ batchTesting ? `测试中... (${batchProgress}%)` : '开始批量测试' }}
          </el-button>
          <el-button 
            @click="stopBatchTest" 
            :disabled="!batchTesting"
            type="danger"
          >
            停止测试
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- 统计信息 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <div class="stat-number">{{ dataset.length }}</div>
            <div class="stat-label">总样本数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <div class="stat-number">{{ testedCount }}</div>
            <div class="stat-label">已测试</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <div class="stat-number">{{ correctCount }}</div>
            <div class="stat-label">正确数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <div class="stat-number">{{ accuracyRate }}%</div>
            <div class="stat-label">准确率</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 批量测试结果摘要 -->
    <el-card class="batch-summary" v-if="batchTestResults.length > 0">
      <template #header>
        <div class="card-header">
          <span>批量测试结果摘要</span>
          <div class="controls">
            <el-button @click="exportBatchResults">导出结果</el-button>
          </div>
        </div>
      </template>
      
      <div class="summary-charts">
        <div class="chart-item">
          <h4>测试结果分布</h4>
          <el-progress 
            type="circle" 
            :percentage="accuracyRate"
            :width="120"
            :stroke-width="10"
            :color="accuracyRate >= 80 ? '#67c23a' : accuracyRate >= 60 ? '#e6a23c' : '#f56c6c'"
          />
          <p>准确率: {{ accuracyRate }}%</p>
        </div>
        
        <div class="chart-item">
          <h4>测试详情</h4>
          <div class="detail-stats">
            <p>总测试数: {{ batchTestResults.length }}</p>
            <p>正确: {{ correctCount }} | 错误: {{ incorrectCount }}</p>
            <p>耗时: {{ batchTestDuration }}秒</p>
          </div>
        </div>
      </div>
    </el-card>

    <!-- 训练集可视化 -->
    <el-card class="dataset-card">
      <template #header>
        <div class="card-header">
          <span>训练集数据</span>
          <div class="controls">
            <el-input 
              v-model="searchQuery" 
              placeholder="搜索问题或SQL..." 
              prefix-icon="Search"
              style="width: 300px; margin-right: 15px;"
            />
            <el-button @click="loadDataset" :loading="loadingDataset">加载数据</el-button>
          </div>
        </div>
      </template>
      
      <el-table
        :data="paginatedDataset"
        v-loading="loadingDataset"
        border
        stripe
        style="width: 100%"
        height="400"
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="question" label="问题" min-width="250" show-overflow-tooltip />
        <el-table-column prop="gold_sql" label="标准SQL" min-width="300" show-overflow-tooltip />
        <el-table-column prop="evidence" label="证据" min-width="150" show-overflow-tooltip />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag 
              v-if="getResultByQuestion(row.question)" 
              :type="getResultByQuestion(row.question).isCorrect ? 'success' : 'danger'"
            >
              {{ getResultByQuestion(row.question).isCorrect ? '✓' : '✗' }}
            </el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button 
              size="small" 
              @click="processRow(row)" 
              :loading="processingRows[row.id]"
              type="primary"
              :disabled="batchTesting"
            >
              测试
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 分页 -->
      <el-pagination
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
        :current-page="currentPage"
        :page-sizes="[10, 20, 50, 100]"
        :page-size="pageSize"
        layout="total, sizes, prev, pager, next, jumper"
        :total="filteredDataset.length"
        style="margin-top: 15px; text-align: center;"
      />
    </el-card>

    <!-- 测试结果 -->
    <el-card class="results-card" v-if="comparisonResults.length > 0">
      <template #header>
        <div class="card-header">
          <span>测试结果</span>
          <div class="controls">
            <el-button @click="clearResults">清空结果</el-button>
          </div>
        </div>
      </template>
      
      <div class="results-list">
        <div 
          v-for="result in comparisonResults" 
          :key="result.id"
          class="result-item"
          :class="{ 'correct': result.isCorrect, 'incorrect': !result.isCorrect }"
        >
          <div class="result-header">
            <h4>样本 #{{ result.id }}: {{ result.question }}</h4>
            <span class="result-status" :class="{ 'success': result.isCorrect, 'error': !result.isCorrect }">
              {{ result.isCorrect ? '✅ 正确' : '❌ 错误' }}
            </span>
          </div>
          
          <div class="result-content">
            <div class="result-section">
              <h5>标准SQL:</h5>
              <pre class="sql-code standard">{{ result.gold_sql }}</pre>
            </div>
            <div class="result-section">
              <h5>生成SQL:</h5>
              <pre class="sql-code generated" :class="{ 'correct': result.isCorrect, 'incorrect': !result.isCorrect }">
                {{ result.generated_sql }}
              </pre>
            </div>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()

// 数据状态
const dataset = ref([])
const searchQuery = ref('')
const currentPage = ref(1)
const pageSize = ref(10)
const loadingDataset = ref(false)
const processingRows = ref({})
const comparisonResults = ref([])

// 模型调优状态
const modelConfig = ref({
  temperature: 0.1,
  top_p: 0.8,
  max_tokens: 200,
  presence_penalty: 0.5,
  frequency_penalty: 0.5
})
const selectedPreset = ref('accurate')
const promptTemplate = ref('basic')
const optimizingPrompt = ref(false)
const applyingFewShot = ref(false)
const tuningExamples = ref([
  { id: 1, question: '列出所有球员的名字', sql: 'SELECT player_name FROM players;', active: true },
  { id: 2, question: '查找年龄大于30岁的球员', sql: 'SELECT * FROM players WHERE age > 30;', active: true },
  { id: 3, question: '统计每个球队的球员数量', sql: 'SELECT team, COUNT(*) FROM players GROUP BY team;', active: true }
])

// 批量测试状态
const batchTesting = ref(false)
const batchTestSize = ref(20)
const batchProgress = ref(0)
const batchStartTime = ref(null)
const batchTestResults = ref([])
let batchTestController = null

// 计算属性
const filteredDataset = computed(() => {
  if (!searchQuery.value) return dataset.value
  
  return dataset.value.filter(item => 
    item.question.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
    item.gold_sql.toLowerCase().includes(searchQuery.value.toLowerCase())
  )
})

const paginatedDataset = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return filteredDataset.value.slice(start, end)
})

// 批量测试相关计算属性
const testedCount = computed(() => {
  return batchTestResults.value.length
})

const correctCount = computed(() => {
  return batchTestResults.value.filter(r => r.is_correct).length
})

const incorrectCount = computed(() => {
  return batchTestResults.value.length - correctCount.value
})

const accuracyRate = computed(() => {
  if (batchTestResults.value.length === 0) return 0
  return Number(((correctCount.value / batchTestResults.value.length) * 100).toFixed(2))
})

const batchTestDuration = computed(() => {
  if (!batchStartTime.value) return 0
  return Number(((Date.now() - batchStartTime.value) / 1000).toFixed(2))
})

// 根据问题获取测试结果
const getResultByQuestion = (question) => {
  return batchTestResults.value.find(r => r.question === question)
}

// 获取调优选项
const loadTuningOptions = async () => {
  try {
    const response = await axios.get('http://localhost:5000/api/tuning-options')
    const options = response.data
    
    // 更新示例
    if (options.examples) {
      tuningExamples.value = options.examples
    }
    
    ElMessage.success('调优选项加载成功')
  } catch (error) {
    console.error('加载调优选项失败:', error)
    ElMessage.error('加载调优选项失败')
  }
}

// 获取当前模型配置
const loadModelConfig = async () => {
  try {
    const response = await axios.get('http://localhost:5000/api/model-config')
    modelConfig.value = { ...response.data }
  } catch (error) {
    console.error('加载模型配置失败:', error)
    ElMessage.error('加载模型配置失败')
  }
}

// 更新模型配置
const updateModelConfig = async () => {
  try {
    const response = await axios.post('http://localhost:5000/api/model-config', modelConfig.value)
    if (response.data.success) {
      ElMessage.success('模型配置已更新')
    }
  } catch (error) {
    console.error('更新模型配置失败:', error)
    ElMessage.error('更新模型配置失败')
  }
}

// 应用预设配置
const applyPresetConfig = (preset) => {
  const presets = {
    creative: {
      temperature: 0.7,
      top_p: 0.9,
      max_tokens: 300
    },
    accurate: {
      temperature: 0.1,
      top_p: 0.8,
      max_tokens: 200
    },
    balanced: {
      temperature: 0.4,
      top_p: 0.85,
      max_tokens: 250
    }
  }
  
  if (presets[preset]) {
    Object.assign(modelConfig.value, presets[preset])
    updateModelConfig()
    ElMessage.success(`${presets[preset].name || preset}配置已应用`)
  }
}

// 更新提示词模板
const updatePromptTemplate = () => {
  // 提示词模板会在下次请求时生效
  ElMessage.info(`提示词模板已设置为: ${promptTemplate.value}`)
}

// 应用提示词优化
const applyPromptOptimization = async () => {
  optimizingPrompt.value = true
  try {
    const response = await axios.post('http://localhost:5000/api/tune-model', {
      method: 'prompt_optimization',
      config: { template: promptTemplate.value }
    })
    
    if (response.data.status === 'success') {
      ElMessage.success(response.data.message)
    }
  } catch (error) {
    console.error('提示词优化失败:', error)
    ElMessage.error('提示词优化失败')
  } finally {
    optimizingPrompt.value = false
  }
}

// 更新示例状态
const updateExampleStatus = (example) => {
  // 这里可以保存示例状态到服务器
  ElMessage.info(`示例 "${example.question}" 已${example.active ? '启用' : '禁用'}`)
}

// 应用少样本学习
const applyFewShotLearning = async () => {
  applyingFewShot.value = true
  try {
    const activeExamples = tuningExamples.value.filter(ex => ex.active)
    
    const response = await axios.post('http://localhost:5000/api/tune-model', {
      method: 'few_shot_tuning',
      config: { examples: activeExamples }
    })
    
    if (response.data.status === 'success') {
      ElMessage.success(response.data.message)
    }
  } catch (error) {
    console.error('少样本学习应用失败:', error)
    ElMessage.error('少样本学习应用失败')
  } finally {
    applyingFewShot.value = false
  }
}

// 加载训练集数据
const loadDataset = async () => {
  loadingDataset.value = true
  try {
    const response = await axios.get('http://localhost:5000/api/train-dataset')
    dataset.value = response.data.map((item, index) => ({
      id: index + 1,
      question: item.question,
      gold_sql: item.SQL,
      evidence: item.evidence || ''
    })).slice(0, 100) // 限制为前100条以提高性能
    
    ElMessage.success(`加载了 ${dataset.value.length} 条训练数据`)
  } catch (error) {
    console.error('加载训练集失败:', error)
    ElMessage.error('加载训练集失败')
    
    // 使用示例数据
    dataset.value = [
      { id: 1, question: "列出所有球员的名字", gold_sql: "SELECT player_name FROM players", evidence: "" },
      { id: 2, question: "查找年龄大于30岁的球员", gold_sql: "SELECT * FROM players WHERE age > 30", evidence: "" },
      { id: 3, question: "统计每个球队的球员数量", gold_sql: "SELECT team, COUNT(*) FROM players GROUP BY team", evidence: "" }
    ]
    ElMessage.info('使用示例数据')
  } finally {
    loadingDataset.value = false
  }
}

// 开始批量测试
const startBatchTest = async () => {
  if (batchTesting.value) return
  
  batchTestController = new AbortController()
  batchTesting.value = true
  batchProgress.value = 0
  batchTestResults.value = []
  batchStartTime.value = Date.now()
  
  try {
    const response = await axios.post(
      'http://localhost:5000/api/batch-test',
      { sample_size: batchTestSize.value },
      { 
        signal: batchTestController.signal,
        timeout: 300000 // 5分钟超时
      }
    )
    
    if (response.data.results) {
      batchTestResults.value = response.data.results
      ElMessage.success(`批量测试完成！准确率: ${response.data.accuracy_rate}%`)
    }
  } catch (error) {
    if (error.code === 'ERR_CANCELED') {
      ElMessage.info('批量测试已停止')
    } else {
      console.error('批量测试失败:', error)
      ElMessage.error(`批量测试失败: ${error.message}`)
    }
  } finally {
    batchTesting.value = false
    batchProgress.value = 0
  }
}

// 停止批量测试
const stopBatchTest = () => {
  if (batchTestController) {
    batchTestController.abort()
    batchTesting.value = false
    batchProgress.value = 0
  }
}

// 导出批量测试结果
const exportBatchResults = () => {
  if (batchTestResults.value.length === 0) {
    ElMessage.warning('没有测试结果可导出')
    return
  }
  
  try {
    // 构建CSV内容
    const headers = ['ID', '问题', '标准SQL', '生成SQL', '是否正确']
    const csvContent = [
      headers.join(','),
      ...batchTestResults.value.map(result => 
        [
          result.id,
          `"${result.question.replace(/"/g, '""')}"`,
          `"${result.expected_sql.replace(/"/g, '""')}"`,
          `"${result.generated_sql.replace(/"/g, '""')}"`,
          result.is_correct ? '是' : '否'
        ].join(',')
      )
    ].join('\n')
    
    // 创建下载链接
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.setAttribute('href', url)
    link.setAttribute('download', `batch_test_results_${new Date().toISOString().slice(0, 19)}.csv`)
    link.style.visibility = 'hidden'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    
    ElMessage.success('批量测试结果已导出')
  } catch (error) {
    console.error('导出失败:', error)
    ElMessage.error('导出失败')
  }
}

// 处理单行数据
const processRow = async (row) => {
  if (batchTesting.value) {
    ElMessage.warning('批量测试进行中，请等待完成后再操作')
    return
  }
  
  processingRows.value[row.id] = true
  try {
    const response = await axios.post('http://localhost:5000/api/generate-sql', {
      query: row.question
    })
    
    const generatedSQL = response.data.sql
    
    // 比较SQL
    const isCorrect = compareSQL(generatedSQL, row.gold_sql)
    
    // 添加到结果
    batchTestResults.value.unshift({
      id: row.id,
      question: row.question,
      expected_sql: row.gold_sql,
      generated_sql: generatedSQL,
      is_correct: isCorrect
    })
    
    ElMessage[isCorrect ? 'success' : 'warning'](
      `样本 #${row.id} - ${isCorrect ? '正确' : '错误'}`
    )
  } catch (error) {
    console.error('处理样本失败:', error)
    ElMessage.error(`样本 #${row.id} 处理失败`)
  } finally {
    processingRows.value[row.id] = false
  }
}

// 比较SQL
const compareSQL = (generated, gold) => {
  const normalize = (sql) => {
    return sql.toLowerCase()
      .replace(/\s+/g, ' ')
      .trim()
      .replace(/;/g, '')
  }
  
  return normalize(generated) === normalize(gold)
}

// 清空结果
const clearResults = () => {
  ElMessageBox.confirm('确定要清空所有测试结果吗？', '确认', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    batchTestResults.value = []
    ElMessage.success('结果已清空')
  })
}

// 分页处理
const handleSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
}

const handleCurrentChange = (page) => {
  currentPage.value = page
}

// 初始化
onMounted(async () => {
  await loadModelConfig()
  await loadTuningOptions()
  await loadDataset()
})
</script>

<style scoped>
.test-page {
  padding: 20px;
  background-color: #f9f9f9;
  min-height: 100vh;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.control-panel {
  margin-bottom: 20px;
}

.control-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 20px;
}

.control-item {
  display: flex;
  align-items: center;
  gap: 10px;
}

.control-label {
  font-weight: 500;
  color: #606266;
}

.tuning-panel {
  margin-bottom: 20px;
}

.tuning-content {
  padding: 10px 0;
}

.tuning-section {
  padding: 10px 0;
}

.tuning-controls {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.tuning-control-item {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.tuning-control-item label {
  font-weight: 500;
  color: #606266;
  min-width: 120px;
}

.examples-controls {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.examples-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  max-height: 200px;
  overflow-y: auto;
}

.example-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px;
  border: 1px solid #ebeef5;
  border-radius: 4px;
  background-color: #fafafa;
}

.example-content {
  flex: 1;
}

.example-question, .example-sql {
  margin: 2px 0;
  font-size: 13px;
}

.example-question strong, .example-sql strong {
  color: #909399;
}

.examples-actions {
  display: flex;
  justify-content: flex-end;
  padding-top: 10px;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  text-align: center;
}

.stat-item {
  padding: 10px;
}

.stat-number {
  font-size: 24px;
  font-weight: bold;
  color: #409EFF;
  margin-bottom: 5px;
}

.stat-label {
  font-size: 14px;
  color: #606266;
}

.batch-summary {
  margin-bottom: 20px;
}

.summary-charts {
  display: flex;
  justify-content: space-around;
  flex-wrap: wrap;
  gap: 20px;
}

.chart-item {
  text-align: center;
  flex: 1;
  min-width: 200px;
}

.chart-item h4 {
  margin-bottom: 15px;
  color: #303133;
}

.detail-stats {
  text-align: left;
  background-color: #f8f9fa;
  padding: 15px;
  border-radius: 4px;
}

.detail-stats p {
  margin: 5px 0;
  color: #606266;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.controls {
  display: flex;
  gap: 10px;
}

.dataset-card, .results-card {
  margin-bottom: 20px;
}

.results-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.result-item {
  border: 1px solid #ebeef5;
  border-radius: 4px;
  padding: 15px;
}

.result-item.correct {
  border-left: 4px solid #67c23a;
}

.result-item.incorrect {
  border-left: 4px solid #f56c6c;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.result-status {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: bold;
}

.result-status.success {
  background-color: #e1f3d8;
  color: #67c23a;
}

.result-status.error {
  background-color: #fde2e2;
  color: #f56c6c;
}

.result-content {
  display: grid;
  grid-template-columns: 1fr;
  gap: 15px;
}

@media (min-width: 768px) {
  .result-content {
    grid-template-columns: 1fr 1fr;
  }
}

.result-section h5 {
  margin: 0 0 8px 0;
  color: #303133;
  font-size: 14px;
}

.sql-code {
  background-color: #f8f9fa;
  border: 1px solid #e9ecef;
  border-radius: 4px;
  padding: 10px;
  margin: 0;
  white-space: pre-wrap;
  word-break: break-all;
  font-family: monospace;
  font-size: 12px;
  line-height: 1.4;
  max-height: 120px;
  overflow-y: auto;
}

.sql-code.standard {
  background-color: #e8f5e9;
  border-color: #c8e6c9;
  color: #2e7d32;
}

.sql-code.generated.correct {
  background-color: #e8f5e9;
  border-color: #c8e6c9;
  color: #2e7d32;
}

.sql-code.generated.incorrect {
  background-color: #ffeaea;
  border-color: #ffcdd2;
  color: #c62828;
}
</style>