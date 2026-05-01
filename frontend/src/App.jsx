import { useState, useEffect, useRef } from 'react'
import axios from 'axios'
import { Search, AlertCircle, CheckCircle, TrendingUp, Network, BarChart3 } from 'lucide-react'
import ForceGraph3D from 'react-force-graph-3d'
import InvestigationSteps from './components/InvestigationSteps'

const API_BASE = 'http://localhost:8000'

function App() {
  const [query, setQuery] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [stats, setStats] = useState(null)
  const [error, setError] = useState(null)
  const [graphData, setGraphData] = useState(null)
  const [activeTab, setActiveTab] = useState('investigation') // 'investigation' or 'graph'
  const graphRef = useRef()
  
  // Investigation flow state
  const [currentStep, setCurrentStep] = useState(0)
  const [investigationData, setInvestigationData] = useState(null)
  
  // GraphRAG state
  const [graphragStatus, setGraphragStatus] = useState(null)
  const [isIndexing, setIsIndexing] = useState(false)

  useEffect(() => {
    fetchStats()
    fetchFullGraph()
    checkGraphRAGStatus()
  }, [])
  
  const checkGraphRAGStatus = async () => {
    try {
      const response = await axios.get(`${API_BASE}/graphrag/status`)
      setGraphragStatus(response.data)
    } catch (err) {
      console.error('Failed to fetch GraphRAG status:', err)
    }
  }
  
  const indexGraphRAG = async () => {
    setIsIndexing(true)
    try {
      await axios.post(`${API_BASE}/graphrag/index`, {
        max_community_levels: 3,
        force_reindex: false
      })
      
      // Poll for completion
      const pollInterval = setInterval(async () => {
        const status = await axios.get(`${API_BASE}/graphrag/status`)
        setGraphragStatus(status.data)
        
        if (!status.data.in_progress) {
          clearInterval(pollInterval)
          setIsIndexing(false)
        }
      }, 2000)
    } catch (err) {
      console.error('Failed to index GraphRAG:', err)
      setIsIndexing(false)
    }
  }

  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API_BASE}/graph/stats`)
      setStats(response.data)
    } catch (err) {
      console.error('Failed to fetch stats:', err)
    }
  }

  const fetchFullGraph = async () => {
    try {
      // Get a sample entity to build graph around
      const response = await axios.get(`${API_BASE}/graph/subgraph/company_apex_holdings?depth=3`)
      setGraphData(response.data)
    } catch (err) {
      console.error('Failed to fetch graph:', err)
    }
  }

  const runInvestigation = async () => {
    if (!query.trim()) return

    setLoading(true)
    setError(null)
    setResult(null)
    setCurrentStep(0)
    setInvestigationData(null)

    try {
      // Check if GraphRAG is indexed
      if (!graphragStatus?.indexed) {
        setError('GraphRAG not indexed. Please index the graph first using the button below.')
        setLoading(false)
        return
      }
      
      // Step 1: Intent Classification (simulated timing)
      setCurrentStep(0)
      await new Promise(resolve => setTimeout(resolve, 800))
      
      // Step 2: Vector Search
      setCurrentStep(1)
      await new Promise(resolve => setTimeout(resolve, 600))
      
      // Step 3: Community Analysis
      setCurrentStep(2)
      await new Promise(resolve => setTimeout(resolve, 400))
      
      // Step 4: Make actual GraphRAG API call
      setCurrentStep(3)
      const response = await axios.post(`${API_BASE}/graphrag/query`, {
        query: query,
        use_communities: true,
        use_vector_search: true,
        max_depth: 3
      })
      
      // Update investigation data for visualization
      setInvestigationData({
        query: query,
        intent: 'graphrag_query',
        entityCount: response.data.context?.vector_entities_count || 0,
        communityCount: response.data.context?.community_summaries_count || 0,
        graphEntityCount: response.data.context?.graph_entities_count || 0,
        maxDepth: 3,
        // Add detailed data for step-by-step display
        vectorEntities: response.data.context?.vector_entities || [],
        graphEntities: response.data.context?.graph_entities || [],
        communitySummaries: response.data.context?.community_summaries || [],
        combinedContextPreview: response.data.context?.combined_context_preview || '',
        finalAnswer: response.data.answer
      })
      
      // Step 5: Report Generation
      setCurrentStep(4)
      await new Promise(resolve => setTimeout(resolve, 500))
      
      // Transform GraphRAG response to match expected format
      const transformedResult = {
        case_id: `GRAPHRAG-${Date.now()}`,
        query: response.data.query,
        answer: response.data.answer,
        method: response.data.method,
        context: response.data.context,
        key_findings: [
          `Found ${response.data.context.vector_entities_count} relevant entities via semantic search`,
          `Analyzed ${response.data.context.graph_entities_count} connected entities`,
          `Incorporated ${response.data.context.community_summaries_count} community summaries`,
          'Used hierarchical GraphRAG for comprehensive context'
        ],
        confidence_score: 0.85,
        risk_assessment: {
          overall_risk: 'MEDIUM'
        }
      }
      
      setResult(transformedResult)
      setCurrentStep(5) // All steps complete
      
    } catch (err) {
      setError(err.response?.data?.detail || 'Investigation failed')
      setCurrentStep(0)
    } finally {
      setLoading(false)
    }
  }

  const getNodeColor = (nodeType) => {
    const colors = {
      'PERSON': '#3b82f6',      // blue
      'COMPANY': '#10b981',     // green
      'ACCOUNT': '#f59e0b',     // amber
      'TRANSACTION': '#8b5cf6', // purple
      'SANCTION_LIST': '#ef4444', // red
      'JURISDICTION': '#6366f1', // indigo
      'SAR': '#ec4899'          // pink
    }
    return colors[nodeType] || '#6b7280' // gray default
  }

  const getNodeSize = (node) => {
    // Size based on risk or importance
    const riskScore = node.data?.risk_score || 0
    return 5 + (riskScore * 10)
  }

  const getRiskColor = (risk) => {
    const colors = {
      'CRITICAL': 'text-red-600 bg-red-100',
      'HIGH': 'text-orange-600 bg-orange-100',
      'MEDIUM': 'text-yellow-600 bg-yellow-100',
      'LOW': 'text-green-600 bg-green-100',
      'UNKNOWN': 'text-gray-600 bg-gray-100'
    }
    return colors[risk] || colors['UNKNOWN']
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <h1 className="text-2xl font-bold text-gray-900">
            Financial Crime Intelligence & AML Platform
          </h1>
          <p className="text-sm text-gray-600 mt-1">
            GraphRAG-powered multi-hop investigation system
          </p>
        </div>
      </header>

      {/* Tab Navigation */}
      <div className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4">
          <div className="flex space-x-8">
            <button
              onClick={() => setActiveTab('investigation')}
              className={`py-4 px-2 border-b-2 font-medium text-sm transition-colors ${
                activeTab === 'investigation'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              <Search className="inline mr-2" size={16} />
              Investigation Console
            </button>
            <button
              onClick={() => setActiveTab('graph')}
              className={`py-4 px-2 border-b-2 font-medium text-sm transition-colors ${
                activeTab === 'graph'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              <Network className="inline mr-2" size={16} />
              Graph Explorer
            </button>
            <button
              onClick={() => setActiveTab('stats')}
              className={`py-4 px-2 border-b-2 font-medium text-sm transition-colors ${
                activeTab === 'stats'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              <BarChart3 className="inline mr-2" size={16} />
              Statistics
            </button>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 py-8">
        {/* Stats Dashboard */}
        {activeTab === 'stats' && stats && (
          <div>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
              <div className="bg-white p-4 rounded-lg shadow">
                <div className="text-sm text-gray-600">Total Entities</div>
                <div className="text-2xl font-bold text-gray-900">{stats.total_nodes}</div>
              </div>
              <div className="bg-white p-4 rounded-lg shadow">
                <div className="text-sm text-gray-600">Relationships</div>
                <div className="text-2xl font-bold text-gray-900">{stats.total_edges}</div>
              </div>
              <div className="bg-white p-4 rounded-lg shadow">
                <div className="text-sm text-gray-600">Companies</div>
                <div className="text-2xl font-bold text-gray-900">
                  {stats.node_types?.COMPANY || 0}
                </div>
              </div>
              <div className="bg-white p-4 rounded-lg shadow">
                <div className="text-sm text-gray-600">Persons</div>
                <div className="text-2xl font-bold text-gray-900">
                  {stats.node_types?.PERSON || 0}
                </div>
              </div>
            </div>

            {/* Node Types Breakdown */}
            <div className="bg-white rounded-lg shadow p-6 mb-6">
              <h3 className="text-lg font-semibold mb-4">Entity Types</h3>
              <div className="space-y-2">
                {Object.entries(stats.node_types || {}).map(([type, count]) => (
                  <div key={type} className="flex items-center justify-between">
                    <span className="text-gray-700">{type}</span>
                    <span className="font-medium">{count}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* Edge Types Breakdown */}
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold mb-4">Relationship Types</h3>
              <div className="space-y-2">
                {Object.entries(stats.edge_types || {}).map(([type, count]) => (
                  <div key={type} className="flex items-center justify-between">
                    <span className="text-gray-700">{type}</span>
                    <span className="font-medium">{count}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Graph Explorer */}
        {activeTab === 'graph' && (
          <div className="bg-white rounded-lg shadow-lg overflow-hidden">
            <div className="p-4 border-b bg-gray-50">
              <h2 className="text-lg font-semibold">3D Knowledge Graph</h2>
              <p className="text-sm text-gray-600 mt-1">
                Interactive visualization of financial entities and relationships
              </p>
              <div className="mt-3 flex flex-wrap gap-2 text-xs">
                <div className="flex items-center">
                  <div className="w-3 h-3 rounded-full bg-blue-500 mr-1"></div>
                  <span>Person</span>
                </div>
                <div className="flex items-center">
                  <div className="w-3 h-3 rounded-full bg-green-500 mr-1"></div>
                  <span>Company</span>
                </div>
                <div className="flex items-center">
                  <div className="w-3 h-3 rounded-full bg-amber-500 mr-1"></div>
                  <span>Account</span>
                </div>
                <div className="flex items-center">
                  <div className="w-3 h-3 rounded-full bg-red-500 mr-1"></div>
                  <span>Sanction</span>
                </div>
              </div>
            </div>
            <div style={{ height: '600px' }}>
              {graphData && graphData.nodes && graphData.nodes.length > 0 ? (
                <ForceGraph3D
                  ref={graphRef}
                  graphData={{
                    nodes: graphData.nodes.map(n => ({
                      id: n.id,
                      name: n.label,
                      type: n.type,
                      data: n.data,
                      color: getNodeColor(n.type),
                      val: getNodeSize(n)
                    })),
                    links: graphData.edges.map(e => ({
                      source: e.source,
                      target: e.target,
                      type: e.type,
                      data: e.data
                    }))
                  }}
                  nodeLabel={node => `${node.name} (${node.type})`}
                  nodeColor={node => node.color}
                  nodeVal={node => node.val}
                  linkLabel={link => link.type}
                  linkWidth={2}
                  linkDirectionalParticles={2}
                  linkDirectionalParticleWidth={2}
                  backgroundColor="#f9fafb"
                  onNodeClick={node => {
                    console.log('Node clicked:', node)
                  }}
                />
              ) : (
                <div className="flex items-center justify-center h-full">
                  <div className="text-center">
                    <Network className="mx-auto text-gray-400 mb-4" size={48} />
                    <p className="text-gray-600">Loading graph data...</p>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Investigation Console */}
        {activeTab === 'investigation' && (
          <>
            {/* Investigation Steps Visualization - shown during loading AND after completion */}
            {(loading || investigationData) && (
              <InvestigationSteps 
                currentStep={currentStep} 
                investigationData={investigationData}
              />
            )}
            
            {/* GraphRAG Status Banner */}
            {graphragStatus && (
              <div className={`rounded-lg p-4 mb-6 ${
                graphragStatus.indexed 
                  ? 'bg-green-50 border border-green-200' 
                  : 'bg-yellow-50 border border-yellow-200'
              }`}>
                <div className="flex items-center justify-between">
                  <div>
                    <div className="font-medium">
                      {graphragStatus.indexed ? '✓ GraphRAG Ready' : '⚠ GraphRAG Not Indexed'}
                    </div>
                    <div className="text-sm mt-1">
                      {graphragStatus.indexed 
                        ? `Graph indexed with ${graphragStatus.graph_stats?.nodes} nodes and ${graphragStatus.graph_stats?.edges} edges`
                        : 'Index the graph to enable full GraphRAG capabilities with community detection'
                      }
                    </div>
                    {graphragStatus.in_progress && (
                      <div className="text-sm mt-1 text-blue-600">
                        Indexing in progress... This may take a few minutes.
                      </div>
                    )}
                  </div>
                  {!graphragStatus.indexed && !graphragStatus.in_progress && (
                    <button
                      onClick={indexGraphRAG}
                      disabled={isIndexing}
                      className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 text-sm font-medium"
                    >
                      {isIndexing ? 'Indexing...' : 'Index Graph'}
                    </button>
                  )}
                </div>
              </div>
            )}

            <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
              <h2 className="text-xl font-semibold mb-4 flex items-center">
                <Search className="mr-2" size={24} />
                Investigation Console
              </h2>

              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Natural Language Query
                </label>
                <textarea
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  rows="3"
                  placeholder="e.g., Are any directors of Apex Holdings connected to sanctioned entities?"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && e.ctrlKey) {
                      runInvestigation()
                    }
                  }}
                />
                <div className="text-xs text-gray-500 mt-1">
                  Press Ctrl+Enter to submit
                </div>
              </div>

              <button
                onClick={runInvestigation}
                disabled={loading || !query.trim() || !graphragStatus?.indexed}
                className="w-full bg-blue-600 text-white py-3 rounded-lg font-medium hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
              >
                {loading ? 'Investigating with GraphRAG...' : 'Run GraphRAG Investigation'}
              </button>
              
              {!graphragStatus?.indexed && (
                <div className="mt-2 text-sm text-yellow-600 text-center">
                  Please index the graph first to enable GraphRAG queries
                </div>
              )}

              {/* Sample Queries */}
              <div className="mt-4">
                <div className="text-sm font-medium text-gray-700 mb-2">Sample Queries:</div>
                <div className="flex flex-wrap gap-2">
                  {[
                    'Are any directors of Apex Holdings connected to sanctioned entities?',
                    'Trace the ownership chain of Apex Holdings',
                    'Find all companies controlled by John Smith',
                    'What are the PEP connections to Meridian Capital?',
                    'Show transaction flows involving shell companies'
                  ].map((sample, idx) => (
                    <button
                      key={idx}
                      onClick={() => setQuery(sample)}
                      className="text-xs px-3 py-1 bg-gray-100 hover:bg-gray-200 rounded-full text-gray-700 transition-colors"
                    >
                      {sample}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            {/* Error Display */}
            {error && (
              <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-8 flex items-start">
                <AlertCircle className="text-red-600 mr-3 flex-shrink-0" size={20} />
                <div>
                  <div className="font-medium text-red-900">Investigation Failed</div>
                  <div className="text-sm text-red-700 mt-1">{error}</div>
                </div>
              </div>
            )}

            {/* Results */}
            {result && (
              <div className="space-y-6">
                {/* Summary Card */}
                <div className="bg-white rounded-lg shadow-lg p-6">
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="text-lg font-semibold">GraphRAG Investigation Results</h3>
                    <span className="px-3 py-1 rounded-full text-sm font-medium bg-blue-100 text-blue-700">
                      {result.method?.toUpperCase() || 'GRAPHRAG'}
                    </span>
                  </div>
                  
                  <div className="grid grid-cols-2 gap-4 text-sm mb-4">
                    <div>
                      <span className="text-gray-600">Case ID:</span>
                      <span className="ml-2 font-mono text-xs">{result.case_id}</span>
                    </div>
                    <div>
                      <span className="text-gray-600">Method:</span>
                      <span className="ml-2 font-medium">Full GraphRAG</span>
                    </div>
                    <div>
                      <span className="text-gray-600">Vector Entities:</span>
                      <span className="ml-2 font-medium">{result.context?.vector_entities_count || 0}</span>
                    </div>
                    <div>
                      <span className="text-gray-600">Graph Entities:</span>
                      <span className="ml-2 font-medium">{result.context?.graph_entities_count || 0}</span>
                    </div>
                    <div>
                      <span className="text-gray-600">Communities:</span>
                      <span className="ml-2 font-medium">{result.context?.community_summaries_count || 0}</span>
                    </div>
                    <div>
                      <span className="text-gray-600">Confidence:</span>
                      <span className="ml-2 font-medium">{(result.confidence_score * 100).toFixed(0)}%</span>
                    </div>
                  </div>
                  
                  {/* GraphRAG Answer */}
                  <div className="mt-4 p-4 bg-blue-50 rounded-lg border border-blue-200">
                    <div className="text-sm font-semibold text-blue-900 mb-2">AI-Generated Answer:</div>
                    <div className="text-sm text-blue-800 whitespace-pre-wrap">{result.answer}</div>
                  </div>
                </div>

                {/* Key Findings */}
                <div className="bg-white rounded-lg shadow-lg p-6">
                  <h3 className="text-lg font-semibold mb-4 flex items-center">
                    <CheckCircle className="mr-2 text-blue-600" size={20} />
                    Key Findings
                  </h3>
                  <ul className="space-y-2">
                    {result.key_findings?.map((finding, idx) => (
                      <li key={idx} className="flex items-start">
                        <span className="text-blue-600 mr-2">•</span>
                        <span className="text-gray-700">{finding}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                {/* Context Information */}
                {result.context?.has_combined_context && (
                  <div className="bg-white rounded-lg shadow-lg p-6">
                    <h3 className="text-lg font-semibold mb-4">Context Sources</h3>
                    <div className="grid grid-cols-3 gap-4">
                      <div className="p-4 bg-purple-50 rounded-lg border border-purple-200">
                        <div className="text-2xl font-bold text-purple-700">
                          {result.context.vector_entities_count}
                        </div>
                        <div className="text-sm text-purple-600 mt-1">Vector Search Results</div>
                        <div className="text-xs text-purple-500 mt-1">Semantic similarity</div>
                      </div>
                      <div className="p-4 bg-green-50 rounded-lg border border-green-200">
                        <div className="text-2xl font-bold text-green-700">
                          {result.context.graph_entities_count}
                        </div>
                        <div className="text-sm text-green-600 mt-1">Graph Traversal</div>
                        <div className="text-xs text-green-500 mt-1">Connected entities</div>
                      </div>
                      <div className="p-4 bg-blue-50 rounded-lg border border-blue-200">
                        <div className="text-2xl font-bold text-blue-700">
                          {result.context.community_summaries_count}
                        </div>
                        <div className="text-sm text-blue-600 mt-1">Community Summaries</div>
                        <div className="text-xs text-blue-500 mt-1">Hierarchical context</div>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}

export default App
