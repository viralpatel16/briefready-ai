
import { useState } from 'react'

import {
  FileCheck2,
  CheckCircle2,
  AlertCircle,
  LoaderCircle,
  Copy,
  Sparkles,
  RotateCcw,
  FileText,
  ListChecks,
  MessageSquare
} from 'lucide-react'

import { analyzeProject } from './services/api'

import './App.css'


const EXAMPLE_REQUEST =
  'Build a modern website with a contact form. Complete it ASAP.'


const STATUS_CLASSES = {
  Confirmed: 'confirmed',
  Unclear: 'unclear',
  Missing: 'missing'
}


function SourceText({ text, evidence }) {

  const position = evidence
    ? text.indexOf(evidence)
    : -1

  if (position === -1) {
    return <span>{text}</span>
  }

  return (
    <>
      {text.slice(0, position)}

      <mark>
        {evidence}
      </mark>

      {text.slice(position + evidence.length)}
    </>
  )
}


function App() {

  const [request, setRequest] = useState('')
  const [result, setResult] = useState(null)

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [feedback, setFeedback] = useState('')

  const [filter, setFilter] = useState('All')
  const [selectedEvidence, setSelectedEvidence] = useState('')

  const [brief, setBrief] = useState('')
  const [checklist, setChecklist] = useState([])
  const [questions, setQuestions] = useState([])


  async function handleAnalyze() {

    if (!request.trim() || loading) return

    setLoading(true)
    setError('')
    setFeedback('')
    setResult(null)
    setSelectedEvidence('')
    setFilter('All')

    try {

      const data = await analyzeProject(request)

      setResult(data)
      setBrief(data.project_brief)

      setChecklist(
        data.deliverables_checklist.map(item => ({
          text: item,
          checked: false
        }))
      )

      setQuestions(data.client_questions)

    } catch (error) {

      setError(
        error.message || 'Something went wrong.'
      )

    } finally {

      setLoading(false)

    }
  }


  function handleReset() {

    setRequest('')
    setResult(null)
    setBrief('')
    setChecklist([])
    setQuestions([])
    setError('')
    setFeedback('')
    setFilter('All')
    setSelectedEvidence('')
  }


  async function copyText(text, label) {

    try {

      await navigator.clipboard.writeText(text)

      setFeedback(`${label} copied successfully.`)

    } catch {

      setFeedback(
        'Copy failed. Please select and copy the text manually.'
      )
    }
  }


  const filteredRequirements = result
    ? result.requirements.filter(item =>
        filter === 'All' || item.status === filter
      )
    : []


  const checklistText = checklist.map(item =>
    `[${item.checked ? 'x' : ' '}] ${item.text}`
  ).join('\n')


  const questionText = questions.map(
    (item, index) =>
      `${index + 1}. [${item.priority}] ${item.question}`
  ).join('\n')


  return (

    <div className="app-shell">

      <header className="topbar">

        <div className="brand">

          <div className="brand-icon">
            <FileCheck2 size={26} />
          </div>

          <div>
            <h1>BriefReady AI</h1>
            <p>Team ByteDetectives</p>
          </div>

        </div>

        <button
          className="secondary-button"
          onClick={handleReset}
          disabled={loading}
        >
          <RotateCcw size={16} />
          New Analysis
        </button>

      </header>


      <main className="workspace">

        <section className="intro">

          <h2>Turn requests into clear project briefs.</h2>

          <p>
            Understand what is confirmed, identify missing
            decisions and ask the right questions.
          </p>

        </section>


        <div className="workspace-grid">

          <aside className="left-column">

            <section className="panel">

              <h3>Client Request</h3>

              <label htmlFor="project-request">
                Paste the original project request
              </label>

              <textarea
                id="project-request"
                className="request-input"
                placeholder="Paste your client's project requirements here..."
                value={request}
                maxLength={10000}
                disabled={loading}
                onChange={event =>
                  setRequest(event.target.value)
                }
              />

              <div className="input-meta">

                <button
                  className="text-button"
                  disabled={loading}
                  onClick={() => setRequest(EXAMPLE_REQUEST)}
                >
                  Use example
                </button>

                <span>
                  {request.length}/10000
                </span>

              </div>

              <button
                className="primary-button"
                disabled={loading || !request.trim()}
                onClick={handleAnalyze}
              >

                {loading
                  ? <LoaderCircle className="spinner" size={19} />
                  : <Sparkles size={19} />
                }

                {loading
                  ? 'Analysing request...'
                  : 'Analyse Request'
                }

              </button>

              <p className="small-note">
                In cloud mode, requests are processed by
                Groq. Do not enter passwords, credentials
                or confidential client information.
              </p>

            </section>


            {result && (

              <section className="panel">

                <h3>Original Source</h3>

                <div className="source-text">

                  <SourceText
                    text={result.original_request}
                    evidence={selectedEvidence}
                  />

                </div>

                <p className="small-note">
                  Select a requirement's evidence to highlight
                  its original wording.
                </p>

              </section>

            )}

          </aside>


          <div
            className="right-column"
            aria-busy={loading}
          >

            {error && (

              <div className="error-panel" role="alert">
                <AlertCircle size={20} />
                <span>{error}</span>
              </div>

            )}


            {loading && (

              <section className="empty-panel panel"
                       role="status">

                <LoaderCircle
                  size={40}
                  className="spinner teal"
                />

                <h3>Reviewing your request</h3>

                <p>
                  Extracting requirements, checking evidence
                  and preparing clarification questions.
                </p>

              </section>

            )}


            {!result && !loading && !error && (

              <section className="empty-panel panel">

                <FileText size={42} className="teal" />

                <h3>Your project review will appear here</h3>

                <p>
                  Paste a client request and select
                  Analyse Request to get started.
                </p>

              </section>

            )}


            {result && !loading && (

              <>

                <div className="stats-grid">

                  {[
                    ['Total Findings', result.summary.total, ''],
                    ['Confirmed', result.summary.confirmed, 'confirmed'],
                    ['Unclear', result.summary.unclear, 'unclear'],
                    ['Missing', result.summary.missing, 'missing']
                  ].map(([label, count, color]) => (

                    <div
                      className={`stat-card ${color}`}
                      key={label}
                    >
                      <span>{label}</span>
                      <strong>{count}</strong>
                    </div>

                  ))}

                </div>


                <section className="panel">

                  <h3>Requirement Review</h3>

                  <div className="filter-row">

                    {['All', 'Confirmed', 'Unclear', 'Missing']
                      .map(status => (

                        <button
                          key={status}
                          aria-pressed={filter === status}
                          className={
                            filter === status
                              ? 'filter active'
                              : 'filter'
                          }
                          onClick={() => setFilter(status)}
                        >
                          {status}
                        </button>

                      ))}

                  </div>


                  {filteredRequirements.length === 0 && (
                    <p className="small-note">
                      No findings in this category.
                    </p>
                  )}


                  {filteredRequirements.map((item, index) => (

                    <article
                      className="requirement-card"
                      key={index}
                    >

                      <div className="requirement-heading">

                        <h4>{item.title}</h4>

                        <span className={
                          `status-badge ${STATUS_CLASSES[item.status]}`
                        }>
                          {item.status}
                        </span>

                      </div>

                      <p>{item.description}</p>

                      <div className="requirement-meta">

                        <span>{item.category}</span>
                        <span>{item.priority} priority</span>

                      </div>

                      {item.evidence && (

                        <button
                          className="evidence-button"
                          onClick={() =>
                            setSelectedEvidence(item.evidence)
                          }
                        >
                          Source: “{item.evidence}”
                        </button>

                      )}

                      <p className="small-note">
                        {item.reason}
                      </p>

                      {item.clarification_question && (

                        <div className="question-preview">
                          {item.clarification_question}
                        </div>

                      )}

                    </article>

                  ))}

                </section>


                {result.warnings.map((warning, index) => (

                  <div className="warning-panel" key={index}>
                    <AlertCircle size={18} />
                    {warning}
                  </div>

                ))}


                <section className="panel">

                  <div className="section-heading">

                    <h3>
                      <FileText size={20} />
                      Editable Project Brief
                    </h3>

                    <button
                      className="secondary-button"
                      onClick={() =>
                        copyText(brief, 'Project brief')
                      }
                    >
                      <Copy size={15} /> Copy
                    </button>

                  </div>

                  <textarea
                    aria-label="Editable project brief"
                    className="brief-input"
                    value={brief}
                    onChange={event =>
                      setBrief(event.target.value)
                    }
                  />

                </section>


                <section className="panel">

                  <div className="section-heading">

                    <h3>
                      <ListChecks size={20} />
                      Deliverables Checklist
                    </h3>

                    <button
                      className="secondary-button"
                      onClick={() =>
                        copyText(checklistText, 'Checklist')
                      }
                    >
                      <Copy size={15} /> Copy
                    </button>

                  </div>

                  {checklist.map((item, index) => (

                    <div
                      className="editable-row"
                      key={index}
                    >

                      <input
                        type="checkbox"
                        aria-label={`Complete deliverable ${index + 1}`}
                        checked={item.checked}
                        onChange={event =>
                          setChecklist(previous =>
                            previous.map((current, i) =>
                              i === index
                                ? {
                                    ...current,
                                    checked: event.target.checked
                                  }
                                : current
                            )
                          )
                        }
                      />

                      <input
                        type="text"
                        aria-label={`Deliverable ${index + 1}`}
                        value={item.text}
                        onChange={event =>
                          setChecklist(previous =>
                            previous.map((current, i) =>
                              i === index
                                ? {
                                    ...current,
                                    text: event.target.value
                                  }
                                : current
                            )
                          )
                        }
                      />

                      <button
                        className="remove-button"
                        aria-label={`Remove deliverable ${index + 1}`}
                        onClick={() =>
                          setChecklist(previous =>
                            previous.filter((_, i) => i !== index)
                          )
                        }
                      >
                        Remove
                      </button>

                    </div>

                  ))}

                  <p className="small-note">
                    Edit the suggested deliverables after
                    reviewing the original requirements.
                  </p>

                </section>


                <section className="panel">

                  <div className="section-heading">

                    <h3>
                      <MessageSquare size={20} />
                      Client Questions
                    </h3>

                    <button
                      className="secondary-button"
                      onClick={() =>
                        copyText(questionText, 'Client questions')
                      }
                    >
                      <Copy size={15} /> Copy
                    </button>

                  </div>


                  {questions.map((item, index) => (

                    <div
                      className="editable-question"
                      key={index}
                    >

                      <div className="requirement-meta">

                        <span className="priority-label">
                          {item.priority} priority
                        </span>

                        <span>{item.category}</span>

                      </div>

                      <textarea
                        aria-label={`Client question ${index + 1}`}
                        value={item.question}
                        rows={2}
                        onChange={event =>
                          setQuestions(previous =>
                            previous.map((current, i) =>
                              i === index
                                ? {
                                    ...current,
                                    question: event.target.value
                                  }
                                : current
                            )
                          )
                        }
                      />

                    </div>

                  ))}

                </section>


                <div className="review-note">
                  <CheckCircle2 size={19} />

                  <p>
                    Review every proposed requirement before
                    sharing the brief with your client.
                    AI analysis is not final client approval.
                  </p>
                </div>

              </>

            )}

            {feedback && (

              <div className="feedback" role="status">
                {feedback}
              </div>

            )}

          </div>

        </div>

      </main>


      <footer>
        BriefReady AI · CodeOfDuty Hackathon · Team ByteDetectives
      </footer>

    </div>
  )
}

export default App
