import { CheckCircle, Loader, Search, Brain, Network, AlertTriangle, ArrowRight, Info } from 'lucide-react'
import { useState } from 'react'

/**
 * Visual step-by-step investigation flow component with detailed I/O
 * Shows exactly what's happening at each step with inputs, outputs, and explanations
 */
const InvestigationSteps = ({ currentStep, investigationData }) => {
  const [expandedStep, setExpandedStep] = useState(null)
  
  // Define all investigation steps with detailed I/O explanations
  const steps = [
    {
      id: 'intent',
      title: 'Step 1: Understanding Your Question',
      description: 'Converting natural language into a structured query',
      icon: Brain,
      input: {
        label: 'INPUT',
        content: investigationData?.query || 'Your natural language question',
        explanation: 'This is exactly what you typed - a question in plain English about financial entities or relationships.',
        actualData: investigationData?.query ? (
          <div className="mt-2 p-2 bg-white rounded border border-purple-300">
            <div className="text-xs font-semibold text-purple-900 mb-1">Your Question:</div>
            <div className="text-sm text-purple-800 font-mono">"{investigationData.query}"</div>
          </div>
        ) : null
      },
      process: {
        label: 'WHAT HAPPENS',
        steps: [
          'The system reads your question word by word',
          'It identifies key terms like company names, people, or financial concepts',
          'It determines what type of answer you need (ownership, sanctions, transactions, etc.)',
          'It prepares the right search strategy based on your question type'
        ],
        why: 'Different questions need different approaches. Asking "Who owns X?" requires different data than "Is X sanctioned?" The system needs to understand your intent first.'
      },
      output: {
        label: 'OUTPUT',
        content: 'Query prepared for GraphRAG processing',
        explanation: 'Your question is now ready to be searched across the knowledge graph using multiple methods.',
        actualData: investigationData?.query ? (
          <div className="mt-2 p-2 bg-white rounded border border-green-300">
            <div className="text-xs font-semibold text-green-900 mb-1">Ready for Processing:</div>
            <div className="text-xs text-green-700">✓ Question parsed and understood</div>
            <div className="text-xs text-green-700">✓ Search strategy determined</div>
            <div className="text-xs text-green-700">✓ Ready to query vector database, communities, and graph</div>
          </div>
        ) : null
      },
      details: 'Preparing GraphRAG query...',
      why: 'GraphRAG uses semantic understanding to find the most relevant information across the entire knowledge graph.'
    },
    {
      id: 'vector',
      title: 'Step 2: Semantic Search (Finding Similar Meanings)',
      description: 'Searching for entities that match the meaning of your question',
      icon: Search,
      input: {
        label: 'INPUT',
        content: 'Your question converted to a mathematical vector (list of numbers)',
        explanation: 'The AI converts your question into 384 numbers that represent its meaning. Similar meanings have similar numbers.',
        actualData: investigationData?.query ? (
          <div className="mt-2 p-2 bg-white rounded border border-purple-300">
            <div className="text-xs font-semibold text-purple-900 mb-1">Question to Search:</div>
            <div className="text-sm text-purple-800 font-mono mb-2">"{investigationData.query}"</div>
            <div className="text-xs text-purple-700">This gets converted to a 384-dimensional vector for semantic matching</div>
          </div>
        ) : null
      },
      process: {
        label: 'WHAT HAPPENS',
        steps: [
          '📊 Your question is converted into a vector using the all-MiniLM-L6-v2 embedding model',
          '🔢 This creates exactly 384 floating-point numbers (e.g., [0.234, -0.891, 0.456, ...]) representing semantic meaning',
          '💾 Every entity in ChromaDB has a pre-computed 384-dimensional vector stored during indexing',
          '📐 The system calculates cosine similarity: similarity = (A · B) / (||A|| × ||B||)',
          '🎯 Cosine similarity ranges from -1 to 1, where 1 = identical meaning, 0 = unrelated, -1 = opposite',
          '🏆 All entities are ranked by similarity score, and the top 5 highest-scoring entities are returned',
          '✨ This works even if exact words don\'t match - "money laundering" matches "financial crime" semantically'
        ],
        why: 'Traditional search only finds exact word matches. Vector search understands meaning. If you ask about "shell companies," it finds entities described as "offshore entities" or "tax havens" even without those exact words.'
      },
      output: {
        label: 'OUTPUT',
        content: investigationData?.entityCount ? 
          `${investigationData.entityCount} most relevant entities found` : 
          'Top matching entities',
        explanation: investigationData?.entityCount ?
          `Found ${investigationData.entityCount} entities whose descriptions are most similar in meaning to your question. These are our starting points.` :
          'The entities whose descriptions best match what you\'re asking about.',
        actualData: investigationData?.vectorEntities?.length > 0 ? (
          <div className="mt-2 p-2 bg-white rounded border border-green-300 max-h-60 overflow-y-auto">
            <div className="text-xs font-semibold text-green-900 mb-2">Top {investigationData.vectorEntities.length} Matching Entities (with similarity scores):</div>
            {investigationData.vectorEntities.map((entity, idx) => (
              <div key={idx} className="mb-3 pb-2 border-b border-green-200 last:border-0">
                <div className="flex justify-between items-start">
                  <div className="text-xs font-semibold text-green-800">#{idx + 1}: {entity.metadata?.name || entity.id || 'Entity'}</div>
                  {entity.distance !== undefined && entity.distance !== null && (
                    <div className="text-xs font-mono bg-green-200 px-2 py-0.5 rounded">
                      similarity: {(1 - entity.distance).toFixed(3)}
                    </div>
                  )}
                </div>
                <div className="text-xs text-green-700 mt-1">
                  <strong>Type:</strong> {entity.metadata?.type || 'Unknown'} | 
                  <strong> ID:</strong> {entity.id}
                </div>
                <div className="text-xs text-green-600 mt-1 italic line-clamp-2">
                  <strong>Description:</strong> {entity.document?.substring(0, 150)}...
                </div>
                {entity.metadata?.risk_score && (
                  <div className="text-xs text-red-600 mt-1">⚠ Risk Score: {entity.metadata.risk_score}</div>
                )}
              </div>
            ))}
            <div className="mt-2 pt-2 border-t border-green-300 text-xs text-green-700">
              <strong>Technical Note:</strong> Similarity scores closer to 1.0 indicate stronger semantic match
            </div>
          </div>
        ) : null
      },
      details: investigationData?.entityCount ? 
        `Found ${investigationData.entityCount} semantically relevant entities` : 
        'Searching vector database...',
      why: 'Vector search finds entities based on meaning, not just keywords. This catches relevant information even when exact terms don\'t match.'
    },
    {
      id: 'communities',
      title: 'Step 3: Community Analysis (Understanding Groups)',
      description: 'Looking at how entities are organized into groups and networks',
      icon: Network,
      input: {
        label: 'INPUT',
        content: 'The entities found in Step 2',
        explanation: 'We take the relevant entities from vector search and look at what communities (groups) they belong to.',
        actualData: investigationData?.vectorEntities?.length > 0 ? (
          <div className="mt-2 p-2 bg-white rounded border border-purple-300">
            <div className="text-xs font-semibold text-purple-900 mb-1">Starting Entities:</div>
            {investigationData.vectorEntities.slice(0, 3).map((entity, idx) => (
              <div key={idx} className="text-xs text-purple-700">• {entity.metadata?.name || entity.id}</div>
            ))}
            <div className="text-xs text-purple-600 mt-1 italic">Looking up which communities these entities belong to...</div>
          </div>
        ) : null
      },
      process: {
        label: 'WHAT HAPPENS',
        steps: [
          '🏘️ During indexing, the Louvain algorithm detected communities using modularity optimization',
          '📊 Modularity measures how well-separated communities are (Q = Σ[(eᵢᵢ - aᵢ²)] where eᵢᵢ = internal edges)',
          '🔄 The algorithm created a 3-level hierarchy: Level 1 (tight clusters) → Level 2 (groups) → Level 3 (networks)',
          '🔍 For each entity from Step 2, we query ChromaDB for community summaries at all 3 levels',
          '📝 Each community summary was pre-generated by an LLM analyzing all members and relationships',
          '🎯 We retrieve the top 2 most relevant communities per level (6 total) using semantic search',
          '💡 This provides both micro-level (immediate connections) and macro-level (ecosystem) context'
        ],
        why: 'Individual entities don\'t tell the full story. Communities reveal organizational structures, business networks, and patterns. A company might look clean alone, but its community might show it\'s part of a suspicious network.'
      },
      output: {
        label: 'OUTPUT',
        content: investigationData?.communityCount ? 
          `${investigationData.communityCount} community summaries retrieved` : 
          'Community context',
        explanation: investigationData?.communityCount ?
          `Retrieved ${investigationData.communityCount} pre-written summaries describing the groups and networks these entities belong to. Each summary explains what the community does and who\'s in it.` :
          'Summaries of the groups and networks that contain relevant entities.',
        actualData: investigationData?.communitySummaries?.length > 0 ? (
          <div className="mt-2 p-2 bg-white rounded border border-green-300 max-h-60 overflow-y-auto">
            <div className="text-xs font-semibold text-green-900 mb-2">Community Summaries Retrieved:</div>
            {investigationData.communitySummaries.map((comm, idx) => (
              <div key={idx} className="mb-3 pb-2 border-b border-green-200 last:border-0">
                <div className="flex justify-between items-start">
                  <div className="text-xs font-semibold text-green-800">
                    Community #{idx + 1} - Level {comm.metadata?.level || '?'}
                  </div>
                  <div className="text-xs font-mono bg-green-200 px-2 py-0.5 rounded">
                    ID: {comm.id}
                  </div>
                </div>
                <div className="text-xs text-green-700 mt-1">
                  <strong>Members:</strong> {comm.metadata?.size || comm.metadata?.member_count || '?'} entities | 
                  <strong> Density:</strong> {comm.metadata?.density ? comm.metadata.density.toFixed(3) : 'N/A'}
                </div>
                <div className="text-xs text-green-600 mt-1 p-2 bg-green-50 rounded">
                  <strong>LLM-Generated Summary:</strong><br/>
                  <span className="italic line-clamp-3">{comm.document?.substring(0, 250)}...</span>
                </div>
              </div>
            ))}
            <div className="mt-2 pt-2 border-t border-green-300 text-xs text-green-700">
              <strong>Technical Note:</strong> Density = (actual edges) / (possible edges). Higher density = tighter community.
            </div>
          </div>
        ) : null
      },
      details: investigationData?.communityCount ? 
        `Analyzed ${investigationData.communityCount} community summaries` : 
        'Retrieving community summaries...',
      why: 'Communities reveal organizational structures and patterns. GraphRAG uses multi-level summaries to understand both details and big picture.'
    },
    {
      id: 'graph',
      title: 'Step 4: Graph Traversal (Following Connections)',
      description: 'Walking through the network to find connected entities',
      icon: Network,
      input: {
        label: 'INPUT',
        content: 'Starting entities from Step 2',
        explanation: 'We begin at the entities found by vector search and explore outward through their connections.',
        actualData: investigationData?.vectorEntities?.length > 0 ? (
          <div className="mt-2 p-2 bg-white rounded border border-purple-300">
            <div className="text-xs font-semibold text-purple-900 mb-1">Starting Points for Traversal:</div>
            {investigationData.vectorEntities.slice(0, 3).map((entity, idx) => (
              <div key={idx} className="text-xs text-purple-700">• {entity.metadata?.name || entity.id} ({entity.metadata?.type || 'Unknown'})</div>
            ))}
            <div className="text-xs text-purple-600 mt-1 italic">Exploring up to {investigationData.maxDepth || 3} steps away from these entities...</div>
          </div>
        ) : null
      },
      process: {
        label: 'WHAT HAPPENS',
        steps: [
          '🚀 Starting from the top 3 entities from Step 2, execute Breadth-First Search (BFS) algorithm',
          '📏 BFS explores layer by layer: depth 0 (start) → depth 1 (neighbors) → depth 2 (neighbors of neighbors) → depth 3',
          '🔗 At each node, follow all outgoing edges: OWNS, DIRECTS, TRANSACTS_WITH, BENEFICIAL_OWNER_OF, etc.',
          '💾 Store each visited node with: {node_id, name, type, depth, risk_score, attributes}',
          '🎯 Maximum depth = 3 hops (configurable). This prevents exponential explosion in large graphs',
          '📊 Track visited nodes in a Set to avoid cycles: if node already visited, skip it',
          '🏁 Result: A subgraph containing all reachable nodes within 3 hops, with their depth labels'
        ],
        why: 'Financial crime often involves chains of entities. Money laundering might go: Person → Company A → Company B → Offshore Account. Graph traversal finds these multi-hop connections that simple searches miss.'
      },
      output: {
        label: 'OUTPUT',
        content: investigationData?.graphEntityCount ? 
          `${investigationData.graphEntityCount} connected entities discovered` : 
          'Network of connected entities',
        explanation: investigationData?.graphEntityCount ?
          `Discovered ${investigationData.graphEntityCount} entities connected to your starting points through various relationships. This includes direct connections and indirect paths.` :
          'All entities connected to your search through relationships in the graph.',
        actualData: investigationData?.graphEntities?.length > 0 ? (
          <div className="mt-2 p-2 bg-white rounded border border-green-300 max-h-60 overflow-y-auto">
            <div className="text-xs font-semibold text-green-900 mb-2">Connected Entities Found via BFS:</div>
            {investigationData.graphEntities.map((entity, idx) => (
              <div key={idx} className="mb-2 pb-2 border-b border-green-200 last:border-0">
                <div className="flex justify-between items-start">
                  <div className="text-xs font-semibold text-green-800">
                    {entity.name || entity.id}
                  </div>
                  <div className="text-xs font-mono bg-green-200 px-2 py-0.5 rounded">
                    depth: {entity.depth !== undefined ? entity.depth : '?'}
                  </div>
                </div>
                <div className="text-xs text-green-700 mt-1">
                  <strong>Type:</strong> {entity.node_type || entity.type || 'Unknown'} | 
                  <strong> ID:</strong> {entity.id}
                </div>
                {entity.jurisdiction && (
                  <div className="text-xs text-green-600">📍 Jurisdiction: {entity.jurisdiction}</div>
                )}
                {entity.risk_score !== undefined && entity.risk_score > 0 && (
                  <div className="text-xs text-red-600">⚠ Risk Score: {entity.risk_score.toFixed(2)}</div>
                )}
                {entity.sanction_status && (
                  <div className="text-xs text-red-700 font-semibold">🚨 SANCTIONED ENTITY</div>
                )}
                {entity.pep_status && (
                  <div className="text-xs text-orange-600">👤 Politically Exposed Person (PEP)</div>
                )}
              </div>
            ))}
            <div className="mt-2 pt-2 border-t border-green-300 text-xs text-green-700">
              <strong>Technical Note:</strong> BFS guarantees shortest path. Depth 0 = starting nodes, Depth 1 = direct connections, etc.
            </div>
          </div>
        ) : null
      },
      details: investigationData?.graphEntityCount ? 
        `Traversed ${investigationData.graphEntityCount} connected entities` : 
        'Following entity relationships...',
      why: 'Graph traversal uncovers hidden connections and multi-hop relationships that simple searches miss.'
    },
    {
      id: 'synthesis',
      title: 'Step 5: AI Synthesis (Putting It All Together)',
      description: 'Combining all information to generate a comprehensive answer',
      icon: Brain,
      input: {
        label: 'INPUT',
        content: 'All context from Steps 2, 3, and 4',
        explanation: 'The AI receives: (1) Relevant entity descriptions from vector search, (2) Community summaries showing group patterns, (3) Connected entities from graph traversal.',
        actualData: investigationData?.entityCount ? (
          <div className="mt-2 p-2 bg-white rounded border border-purple-300">
            <div className="text-xs font-semibold text-purple-900 mb-2">Combined Context Being Analyzed:</div>
            <div className="text-xs text-purple-700">📊 {investigationData.entityCount} entities from vector search</div>
            <div className="text-xs text-purple-700">🏘️ {investigationData.communityCount} community summaries</div>
            <div className="text-xs text-purple-700">🔗 {investigationData.graphEntityCount} connected entities from graph</div>
            {investigationData.combinedContextPreview && (
              <div className="mt-2 p-2 bg-purple-100 rounded text-xs text-purple-800 max-h-32 overflow-y-auto">
                <div className="font-semibold mb-1">Context Preview:</div>
                <div className="whitespace-pre-wrap">{investigationData.combinedContextPreview}</div>
              </div>
            )}
          </div>
        ) : null
      },
      process: {
        label: 'WHAT HAPPENS',
        steps: [
          '🤖 All context is combined into a single prompt sent to Groq API (llama-3.3-70b-versatile model)',
          '📝 Prompt structure: System prompt + Question + Community summaries + Entity descriptions + Graph connections',
          '🧠 The LLM processes ~1500 tokens of context using its 128K token context window',
          '🔍 It performs multi-hop reasoning: "Entity A connects to B, B is in community C with D, D is sanctioned"',
          '📊 The model generates structured output with: Direct answer + Key findings + Risk assessment + Recommendations',
          '⚡ Groq\'s LPU (Language Processing Unit) delivers ~300 tokens/second inference speed',
          '✅ Response is parsed and formatted into the final investigation report you see'
        ],
        why: 'Humans can\'t process hundreds of entities and relationships at once. The AI synthesizes everything into a clear, evidence-based answer that directly addresses your question.'
      },
      output: {
        label: 'OUTPUT',
        content: 'Comprehensive investigation report',
        explanation: 'A detailed answer to your question with: (1) Direct answer, (2) Key findings with evidence, (3) Risk assessment, (4) Recommended actions.',
        actualData: investigationData?.finalAnswer ? (
          <div className="mt-2 p-2 bg-white rounded border border-green-300 max-h-60 overflow-y-auto">
            <div className="text-xs font-semibold text-green-900 mb-2">LLM-Generated Investigation Report:</div>
            <div className="text-xs bg-green-50 p-2 rounded mb-2">
              <strong>Model:</strong> llama-3.3-70b-versatile (Groq API)<br/>
              <strong>Context Size:</strong> ~{investigationData.combinedContextPreview?.length || 1500} characters<br/>
              <strong>Input Tokens:</strong> ~{Math.ceil((investigationData.combinedContextPreview?.length || 1500) / 4)} tokens<br/>
              <strong>Response Time:</strong> ~2-3 seconds
            </div>
            <div className="text-sm text-green-800 whitespace-pre-wrap p-2 bg-white border border-green-200 rounded">
              {investigationData.finalAnswer}
            </div>
            <div className="mt-2 pt-2 border-t border-green-300 text-xs text-green-700">
              <strong>Technical Note:</strong> The LLM synthesized {investigationData.entityCount} entities, {investigationData.communityCount} communities, and {investigationData.graphEntityCount} graph connections into this answer.
            </div>
          </div>
        ) : null
      },
      details: 'Reasoning over combined context...',
      why: 'The AI synthesizes information from vector search, communities, and graph traversal into a coherent, evidence-based answer.'
    }
  ]

  const getStepStatus = (stepIndex) => {
    if (currentStep > stepIndex) return 'completed'
    if (currentStep === stepIndex) return 'active'
    return 'pending'
  }

  const getStepIcon = (step, status) => {
    const IconComponent = step.icon
    
    if (status === 'completed') {
      return <CheckCircle className="text-green-500" size={24} />
    } else if (status === 'active') {
      return <Loader className="text-blue-500 animate-spin" size={24} />
    } else {
      return <IconComponent className="text-gray-300" size={24} />
    }
  }

  return (
    <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
      <div className="flex items-center mb-6">
        <AlertTriangle className="text-blue-600 mr-3" size={24} />
        <div>
          <h3 className="text-lg font-semibold">GraphRAG Investigation Pipeline</h3>
          <p className="text-sm text-gray-600">See exactly what happens at each step with inputs, processing, and outputs</p>
        </div>
      </div>

      <div className="space-y-8">
        {steps.map((step, index) => {
          const status = getStepStatus(index)
          const isExpanded = expandedStep === index
          const canExpand = status === 'active' || status === 'completed'
          
          return (
            <div key={step.id} className="relative">
              {/* Connector line */}
              {index < steps.length - 1 && (
                <div 
                  className={`absolute left-3 top-12 w-0.5 h-full ${
                    status === 'completed' ? 'bg-green-500' : 'bg-gray-200'
                  }`}
                />
              )}

              <div className="flex items-start">
                {/* Icon */}
                <div className="flex-shrink-0 mr-4 relative z-10 bg-white">
                  {getStepIcon(step, status)}
                </div>

                {/* Content */}
                <div className="flex-1 min-w-0">
                  {/* Title */}
                  <div className={`font-semibold text-base ${
                    status === 'completed' ? 'text-green-700' :
                    status === 'active' ? 'text-blue-700' :
                    'text-gray-400'
                  }`}>
                    {step.title}
                  </div>

                  {/* Description */}
                  <div className={`text-sm mt-1 ${
                    status === 'completed' ? 'text-green-600' :
                    status === 'active' ? 'text-blue-600' :
                    'text-gray-400'
                  }`}>
                    {step.description}
                  </div>

                  {/* Quick status */}
                  {(status === 'active' || status === 'completed') && (
                    <div className={`mt-3 p-3 rounded-lg border ${
                      status === 'completed' 
                        ? 'bg-green-50 border-green-200' 
                        : 'bg-blue-50 border-blue-200'
                    }`}>
                      <div className={`text-sm font-medium ${
                        status === 'completed' ? 'text-green-800' : 'text-blue-800'
                      }`}>
                        {status === 'completed' ? '✓ ' : '→ '}
                        {step.details}
                      </div>
                    </div>
                  )}

                  {/* Expand button for detailed view */}
                  {canExpand && (
                    <button
                      onClick={() => setExpandedStep(isExpanded ? null : index)}
                      className="mt-3 text-sm text-blue-600 hover:text-blue-700 font-medium flex items-center"
                    >
                      <Info size={14} className="mr-1" />
                      {isExpanded ? 'Hide details' : 'Show detailed input/output'}
                    </button>
                  )}

                  {/* Detailed I/O view */}
                  {isExpanded && (
                    <div className="mt-4 space-y-4 border-l-4 border-blue-300 pl-4">
                      {/* INPUT */}
                      <div className="bg-purple-50 rounded-lg p-4 border border-purple-200">
                        <div className="flex items-center mb-2">
                          <ArrowRight className="text-purple-600 mr-2" size={16} />
                          <span className="font-bold text-purple-900 text-sm">{step.input.label}</span>
                        </div>
                        <div className="text-sm font-medium text-purple-800 mb-2">
                          {step.input.content}
                        </div>
                        <div className="text-xs text-purple-700 italic">
                          {step.input.explanation}
                        </div>
                        {step.input.actualData && (
                          <div className="mt-3">
                            {step.input.actualData}
                          </div>
                        )}
                      </div>

                      {/* PROCESS */}
                      <div className="bg-blue-50 rounded-lg p-4 border border-blue-200">
                        <div className="flex items-center mb-2">
                          <Brain className="text-blue-600 mr-2" size={16} />
                          <span className="font-bold text-blue-900 text-sm">{step.process.label}</span>
                        </div>
                        <ol className="text-sm text-blue-800 space-y-1 mb-3 list-decimal list-inside">
                          {step.process.steps.map((processStep, idx) => (
                            <li key={idx}>{processStep}</li>
                          ))}
                        </ol>
                        <div className="mt-3 pt-3 border-t border-blue-300">
                          <div className="text-xs font-semibold text-blue-900 mb-1">💡 Why this matters:</div>
                          <div className="text-xs text-blue-700 italic">{step.process.why}</div>
                        </div>
                      </div>

                      {/* OUTPUT */}
                      <div className="bg-green-50 rounded-lg p-4 border border-green-200">
                        <div className="flex items-center mb-2">
                          <CheckCircle className="text-green-600 mr-2" size={16} />
                          <span className="font-bold text-green-900 text-sm">{step.output.label}</span>
                        </div>
                        <div className="text-sm font-medium text-green-800 mb-2">
                          {step.output.content}
                        </div>
                        <div className="text-xs text-green-700 italic mb-2">
                          {step.output.explanation}
                        </div>
                        {step.output.actualData && (
                          <div className="mt-3">
                            {step.output.actualData}
                          </div>
                        )}
                        {step.output.examples && !step.output.actualData && (
                          <div className="mt-2 pt-2 border-t border-green-300">
                            <div className="text-xs font-semibold text-green-900 mb-1">Examples:</div>
                            {step.output.examples.map((example, idx) => (
                              <div key={idx} className="text-xs text-green-700 ml-2">• {example}</div>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>
          )
        })}
      </div>

      {/* Progress bar at bottom */}
      <div className="mt-6 pt-4 border-t">
        <div className="flex items-center justify-between text-sm text-gray-600 mb-2">
          <span>Overall Progress</span>
          <span>{Math.round((currentStep / steps.length) * 100)}%</span>
        </div>
        <div className="w-full bg-gray-200 rounded-full h-2">
          <div 
            className="bg-blue-600 h-2 rounded-full transition-all duration-500"
            style={{ width: `${(currentStep / steps.length) * 100}%` }}
          />
        </div>
      </div>
    </div>
  )
}

export default InvestigationSteps
