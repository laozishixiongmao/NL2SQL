<template>
  <div class="home-page">
    <!-- 系统状态卡片 -->
    <el-card class="status-card" shadow="always">
      <template #header>
        <div class="card-header">
          <span>系统状态</span>
          <el-button 
            size="small" 
            @click="checkSystemHealth" 
            :loading="healthLoading"
          >
            检查状态
          </el-button>
        </div>
      </template>
      
      <div class="status-content">
        <el-descriptions :column="3" border>
          <el-descriptions-item label="整体状态">
            <el-tag :type="systemStatus.overall_healthy ? 'success' : 'danger'">
              {{ systemStatus.overall_healthy ? '正常' : '异常' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="数据库连接">
            <el-tag :type="systemStatus.database_connected ? 'success' : 'danger'">
              {{ systemStatus.database_connected ? '已连接' : '未连接' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="Ollama连接">
            <el-tag :type="systemStatus.ollama_connected ? 'success' : 'danger'">
              {{ systemStatus.ollama_connected ? '已连接' : '未连接' }}
            </el-tag>
          </el-descriptions-item>
        </el-descriptions>
      </div>
    </el-card>

    <!-- 输入区域 -->
    <el-card class="input-card" shadow="always">
      <template #header>
        <div class="card-header">
          <span>Natural Language Query</span>
        </div>
      </template>
      
      <div class="input-section">
        <el-input
          v-model="naturalLanguageQuery"
          :rows="3"
          type="textarea"
          placeholder="请输入自然语言查询，例如：'列出所有球员的名字'"
          maxlength="500"
          show-word-limit
        />
        
        <div class="button-group">
          <el-button type="primary" @click="generateSQL" :loading="generating">
            生成SQL
          </el-button>
          <el-button type="success" @click="executeSQL" :loading="executing" :disabled="!generatedSQL">
            执行SQL
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- SQL展示区域 -->
    <el-card class="sql-card" shadow="always" v-if="generatedSQL">
      <template #header>
        <div class="card-header">
          <span>Generated SQL</span>
          <el-button 
            size="small" 
            @click="copySQL"
            :icon="Copied ? DocumentCopy : CopyDocument"
          >
            {{ Copied ? '已复制' : '复制' }}
          </el-button>
        </div>
      </template>
      
      <el-input
        v-model="generatedSQL"
        type="textarea"
        :rows="4"
        readonly
        class="sql-display"
      />
      
      <div class="sql-info" v-if="sqlExplanation || sqlConfidence !== undefined">
        <el-divider />
        <div class="info-item" v-if="sqlExplanation">
          <span class="info-label">说明:</span>
          <span class="info-value">{{ sqlExplanation }}</span>
        </div>
        <div class="info-item" v-if="sqlConfidence !== undefined">
          <span class="info-label">置信度:</span>
          <el-progress 
            :percentage="sqlConfidence * 100" 
            :color="getConfidenceColor(sqlConfidence)"
            :show-text="false"
            style="width: 200px; margin-left: 10px;"
          />
          <span class="info-value">{{ (sqlConfidence * 100).toFixed(1) }}%</span>
        </div>
      </div>
    </el-card>

    <!-- 执行结果区域 -->
    <el-card class="result-card" shadow="hover" v-if="executionResult">
      <template #header>
        <div class="card-header">
          <span>查询结果</span>
          <div class="result-actions">
            <el-button 
              size="small" 
              @click="exportResults" 
              :disabled="!executionResult.rows.length"
              title="导出结果为CSV">
              <el-icon><Download /></el-icon>
            </el-button>
            <span class="result-info">
              共 {{ executionResult.rowCount }} 条记录
            </span>
          </div>
        </div>
      </template>
      
      <div class="table-container">
        <el-table
          :data="paginatedRows"
          border
          stripe
          style="width: 100%"
          v-loading="executing"
          max-height="400"
          :default-sort="{ prop: executionResult.columns[0], order: 'ascending' }"
        >
          <el-table-column
            v-for="column in executionResult.columns"
            :key="column"
            :prop="column"
            :label="column"
            :min-width="Math.max(120, column.length * 10)"
            sortable
          />
        </el-table>
        
        <!-- 分页 -->
        <el-pagination
          v-if="executionResult.rows.length > pageSize"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
          :current-page="currentPage"
          :page-sizes="[10, 20, 50, 100]"
          :page-size="pageSize"
          layout="total, sizes, prev, pager, next, jumper"
          :total="executionResult.rowCount"
          style="margin-top: 15px; text-align: center;"
        />
      </div>
    </el-card>

    <!-- 自定义SQL执行区域 -->
    <el-card class="custom-sql-card">
      <template #header>
        <div class="card-header">
          <span>自定义SQL执行</span>
        </div>
      </template>
      
      <div class="custom-sql-content">
        <div class="sql-editor-container">
          <label>输入自定义SQL语句:</label>
          <el-input
            v-model="customSql"
            :autosize="{ minRows: 3, maxRows: 8 }"
            type="textarea"
            placeholder="例如: SELECT * FROM matchs LIMIT 10; 或 SELECT HomeTeam, AwayTeam FROM matchs WHERE FTR = 'H';"
            class="sql-textarea"
          />
        </div>
        
        <div class="execute-controls">
          <el-button 
            type="primary" 
            @click="executeCustomSql"
            :loading="executingCustomSql"
            :disabled="!customSql.trim()"
          >
            {{ executingCustomSql ? '执行中...' : '执行SQL' }}
          </el-button>
          <el-button @click="clearCustomSqlResult">清空</el-button>
        </div>
        
        <!-- 自定义SQL结果展示 -->
        <el-card v-if="customSqlResult" class="custom-result-card">
          <template #header>
            <div class="card-header">
              <span>自定义SQL结果</span>
              <div class="result-info">
                <span class="row-count">{{ customSqlResult.row_count }} 行</span>
                <span class="exec-time">{{ customSqlResult.execution_time?.toFixed(3) }}s</span>
              </div>
            </div>
          </template>
          
          <el-table
            :data="customSqlResult.result"
            border
            stripe
            style="width: 100%"
            max-height="400"
          >
            <el-table-column
              v-for="column in customSqlResult.columns"
              :key="column"
              :prop="column"
              :label="column"
              show-overflow-tooltip
            />
          </el-table>
        </el-card>
      </div>
    </el-card>

    <!-- 错误信息 -->
    <el-alert
      v-if="errorMessage"
      :title="errorMessage"
      type="error"
      :closable="false"
      show-icon
    />
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'
import { ElMessage, ElNotification } from 'element-plus'
import { CopyDocument, DocumentCopy, Download } from '@element-plus/icons-vue'

// 状态管理
const naturalLanguageQuery = ref('')
const generatedSQL = ref('')
const executionResult = ref(null)
const errorMessage = ref('')
const generating = ref(false)
const executing = ref(false)
const healthLoading = ref(false)
const Copied = ref(false)

// 自定义SQL执行状态
const customSql = ref('')
const customSqlResult = ref(null)
const executingCustomSql = ref(false)

// 分页相关
const currentPage = ref(1)
const pageSize = ref(20)

// 系统状态
const systemStatus = ref({
  overall_healthy: false,
  database_connected: false,
  ollama_connected: false
})

// SQL相关信息
const sqlExplanation = ref('')
const sqlConfidence = ref(undefined)

// API基础URL
const API_BASE = 'http://localhost:5000/api'

// 计算属性：分页后的数据
const paginatedRows = computed(() => {
  if (!executionResult.value || !executionResult.value.rows) {
    return []
  }
  
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return executionResult.value.rows.slice(start, end)
})

// 执行自定义SQL
const executeCustomSql = async () => {
  if (!customSql.value.trim()) {
    ElMessage.warning('请输入SQL语句')
    return
  }
  
  executingCustomSql.value = true
  try {
    const response = await axios.post(`${API_BASE}/execute-custom-sql`, {
      sql: customSql.value
    })
    
    if (response.data.success) {
      customSqlResult.value = response.data
      ElMessage.success(response.data.message || '自定义SQL执行成功')
    } else {
      ElMessage.error(response.data.error || '执行失败')
    }
  } catch (err) {
    console.error('执行自定义SQL失败:', err)
    ElMessage.error(err.response?.data?.error || '执行自定义SQL失败')
  } finally {
    executingCustomSql.value = false
  }
}

// 清空自定义SQL结果
const clearCustomSqlResult = () => {
  customSql.value = ''
  customSqlResult.value = null
  ElMessage.info('已清空自定义SQL及结果')
}

// 检查系统健康状态
const checkSystemHealth = async () => {
  healthLoading.value = true
  try {
    const response = await axios.get(`${API_BASE}/health`)
    systemStatus.value = response.data
    ElMessage.success('系统健康检查完成')
  } catch (error) {
    ElMessage.error('系统健康检查失败')
    console.error('Health check failed:', error)
  } finally {
    healthLoading.value = false
  }
}

// 生成SQL
const generateSQL = async () => {
  if (!naturalLanguageQuery.value.trim()) {
    ElMessage.warning('请输入查询语句')
    return
  }

  generating.value = true
  errorMessage.value = ''

  try {
    const response = await axios.post(`${API_BASE}/generate-sql`, {
      query: naturalLanguageQuery.value.trim()
    })

    generatedSQL.value = response.data.sql
    sqlExplanation.value = response.data.explanation
    sqlConfidence.value = response.data.confidence

    ElMessage.success('SQL生成成功')
  } catch (error) {
    errorMessage.value = 'SQL生成失败：' + (error.response?.data?.error || error.message)
    ElMessage.error('SQL生成失败')
    console.error('Generate SQL failed:', error)
  } finally {
    generating.value = false
  }
}

// 执行SQL
const executeSQL = async () => {
  if (!generatedSQL.value.trim()) {
    ElMessage.warning('没有可执行的SQL语句')
    return
  }

  executing.value = true
  errorMessage.value = ''
  
  try {
    const response = await axios.post(`${API_BASE}/execute-sql`, {
      sql: generatedSQL.value.trim()
    })
    
    executionResult.value = response.data
    // 重置分页
    currentPage.value = 1
    ElMessage.success('SQL执行成功')
  } catch (error) {
    errorMessage.value = 'SQL执行失败：' + (error.response?.data?.error || error.message)
    ElMessage.error('SQL执行失败')
    console.error('Execute SQL failed:', error)
  } finally {
    executing.value = false
  }
}

// 复制SQL到剪贴板
const copySQL = async () => {
  try {
    await navigator.clipboard.writeText(generatedSQL.value)
    Copied.value = true
    ElMessage.success('SQL已复制到剪贴板')
    
    setTimeout(() => {
      Copied.value = false
    }, 2000)
  } catch (err) {
    console.error('复制失败:', err)
    ElMessage.error('复制失败')
  }
}

// 导出结果为CSV
const exportResults = () => {
  if (!executionResult.value || !executionResult.value.rows.length) {
    ElMessage.warning('没有数据可导出')
    return
  }

  try {
    // 构建CSV内容
    const headers = executionResult.value.columns
    const csvContent = [
      headers.join(','),
      ...executionResult.value.rows.map(row => 
        headers.map(col => {
          const cellValue = String(row[col])
          // 转义包含逗号或引号的值
          if (cellValue.includes(',') || cellValue.includes('"') || cellValue.includes('\n')) {
            return `"${cellValue.replace(/"/g, '""')}"`
          }
          return cellValue
        }).join(',')
      )
    ].join('\n')

    // 创建下载链接
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.setAttribute('href', url)
    link.setAttribute('download', `sql_results_${new Date().toISOString().slice(0, 19)}.csv`)
    link.style.visibility = 'hidden'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)

    ElMessage.success('结果已导出为CSV')
  } catch (error) {
    console.error('导出失败:', error)
    ElMessage.error('导出失败')
  }
}

// 分页事件处理
const handleSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
}

const handleCurrentChange = (page) => {
  currentPage.value = page
}

// 置信度颜色
const getConfidenceColor = (confidence) => {
  if (confidence >= 0.8) return '#67c23a'  // 绿色
  if (confidence >= 0.6) return '#e6a23c'  // 黄色
  return '#f56c6c'  // 红色
}

// 页面加载时检查系统状态
onMounted(() => {
  checkSystemHealth()
})
</script>

<style scoped>
.home-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.layout-container {
  min-height: 100vh;
}

.header {
  background: linear-gradient(135deg, #74b9ff, #0984e3);
  color: white;
  padding: 0 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.main {
  padding: 20px 0;
}

.content-wrapper {
  max-width: 100%;
}

.status-card, .input-card, .sql-card, .result-card, .custom-sql-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.custom-sql-content {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.sql-editor-container {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.sql-textarea {
  font-family: 'Courier New', monospace;
}

.execute-controls {
  display: flex;
  gap: 10px;
  justify-content: flex-start;
}

.custom-result-card {
  margin-top: 15px;
}

.input-section {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.button-group {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
}

.sql-display {
  font-family: 'Courier New', monospace;
  background-color: #f8f9fa;
}

.sql-info {
  margin-top: 15px;
}

.info-item {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
}

.info-label {
  font-weight: bold;
  margin-right: 10px;
  color: #606266;
}

.info-value {
  color: #909399;
}

.result-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.result-info {
  color: #666;
  font-size: 14px;
}

.table-container {
  overflow-x: auto;
}

.el-table {
  min-width: 100%;
}
</style>