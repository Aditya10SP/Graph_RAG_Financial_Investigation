import { CheckCircle, Circle, Loader } from 'lucide-react'

const InvestigationFlow = ({ currentStep, steps }) => {
  const getStepIcon = (_step, index) => {
    if (index < currentStep) {
      return <CheckCircle className="text-green-500" size={24} />
    } else if (index === currentStep) {
      return <Loader className="text-blue-500 animate-spin" size={24} />
    } else {
      return <Circle className="text-gray-300" size={24} />
    }
  }

  const getStepStatus = (index) => {
    if (index < currentStep) return 'completed'
    if (index === currentStep) return 'active'
    return 'pending'
  }

  return (
    <div className="bg-white rounded-lg shadow p-6 mb-6">
      <h3 className="text-lg font-semibold mb-4">Investigation Pipeline</h3>
      <div className="space-y-4">
        {steps.map((step, index) => {
          const status = getStepStatus(index)
          return (
            <div key={index} className="flex items-start">
              <div className="flex-shrink-0 mr-4">
                {getStepIcon(step, index)}
              </div>
              <div className="flex-1">
                <div className={`font-medium ${
                  status === 'completed' ? 'text-green-700' :
                  status === 'active' ? 'text-blue-700' :
                  'text-gray-400'
                }`}>
                  Step {index + 1}: {step.title}
                </div>
                <div className={`text-sm mt-1 ${
                  status === 'completed' ? 'text-green-600' :
                  status === 'active' ? 'text-blue-600' :
                  'text-gray-400'
                }`}>
                  {step.description}
                </div>
                {step.result && status === 'completed' && (
                  <div className="mt-2 p-2 bg-green-50 rounded text-sm text-green-800">
                    ✓ {step.result}
                  </div>
                )}
                {step.details && status === 'active' && (
                  <div className="mt-2 p-2 bg-blue-50 rounded text-sm text-blue-800">
                    → {step.details}
                  </div>
                )}
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}

export default InvestigationFlow
