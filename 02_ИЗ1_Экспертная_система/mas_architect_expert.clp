;;; ============================================================
;;; MASArchitectExpert
;;; Expert system for choosing a multi-agent system architecture.
;;;
;;; Discipline: Intelligent Information Systems and Technologies
;;; Assignment: Individual Assignment 1
;;; Topic: Multi-agent systems
;;; Author: Sidorenko M. V.
;;;
;;; The file is intentionally ASCII-compatible because CLIPS IDE on
;;; Windows may work incorrectly with Cyrillic paths and strings.
;;; ============================================================

;;; -----------------------------
;;; Fact templates
;;; -----------------------------

(deftemplate problem
   (slot name)
   (slot environment)          ; static / dynamic / partly-dynamic
   (slot agent-count)          ; few / medium / many
   (slot coordination)         ; centralized / distributed / hierarchical / mixed
   (slot goals)                ; common / individual / mixed
   (slot communication)        ; none / optional / required / intensive
   (slot resource-conflict)    ; yes / no / possible
   (slot real-time)            ; yes / no / soft
   (slot fault-tolerance)      ; low / medium / high
   (slot learning-needed)      ; yes / no / useful
   (slot human-control)        ; none / partial / full
   (slot planning-needed)      ; yes / no / partial
   (slot task-distribution))   ; low / medium / high

(deftemplate score
   (slot category)             ; architecture / agent-type / coordination / protocol
   (slot value)
   (slot amount)
   (slot source))

(deftemplate recommendation
   (slot type)
   (slot value)
   (slot reason))

(deftemplate risk
   (slot type)
   (slot level)
   (slot reason))

(deftemplate explanation
   (slot text))

(deftemplate fired
   (slot name))

(defglobal
   ?*line* = "------------------------------------------------------------")

;;; -----------------------------
;;; Utility functions
;;; -----------------------------

(deffunction sum-score (?category ?value)
   (bind ?total 0)
   (do-for-all-facts ((?s score))
      (and (eq ?s:category ?category) (eq ?s:value ?value))
      (bind ?total (+ ?total ?s:amount)))
   (return ?total))

(deffunction best-architecture ()
   (bind ?centralized (sum-score architecture centralized))
   (bind ?decentralized (sum-score architecture decentralized))
   (bind ?hierarchical (sum-score architecture hierarchical))
   (bind ?hybrid (sum-score architecture hybrid))
   (bind ?best centralized)
   (bind ?best-score ?centralized)
   (if (> ?decentralized ?best-score) then
      (bind ?best decentralized)
      (bind ?best-score ?decentralized))
   (if (> ?hierarchical ?best-score) then
      (bind ?best hierarchical)
      (bind ?best-score ?hierarchical))
   (if (> ?hybrid ?best-score) then
      (bind ?best hybrid)
      (bind ?best-score ?hybrid))
   (return ?best))

(deffunction best-agent-type ()
   (bind ?reactive (sum-score agent-type reactive))
   (bind ?intelligent (sum-score agent-type intelligent))
   (bind ?bdi (sum-score agent-type bdi))
   (bind ?hybrid (sum-score agent-type hybrid))
   (bind ?adaptive (sum-score agent-type adaptive))
   (bind ?best reactive)
   (bind ?best-score ?reactive)
   (if (> ?intelligent ?best-score) then
      (bind ?best intelligent)
      (bind ?best-score ?intelligent))
   (if (> ?bdi ?best-score) then
      (bind ?best bdi)
      (bind ?best-score ?bdi))
   (if (> ?hybrid ?best-score) then
      (bind ?best hybrid)
      (bind ?best-score ?hybrid))
   (if (> ?adaptive ?best-score) then
      (bind ?best adaptive)
      (bind ?best-score ?adaptive))
   (return ?best))

(deffunction best-coordination ()
   (bind ?cooperative (sum-score coordination cooperative))
   (bind ?contract (sum-score coordination contract-net))
   (bind ?auction (sum-score coordination auction))
   (bind ?blackboard (sum-score coordination blackboard))
   (bind ?direct (sum-score coordination direct-message))
   (bind ?negotiation (sum-score coordination negotiation))
   (bind ?best cooperative)
   (bind ?best-score ?cooperative)
   (if (> ?contract ?best-score) then
      (bind ?best contract-net)
      (bind ?best-score ?contract))
   (if (> ?auction ?best-score) then
      (bind ?best auction)
      (bind ?best-score ?auction))
   (if (> ?blackboard ?best-score) then
      (bind ?best blackboard)
      (bind ?best-score ?blackboard))
   (if (> ?direct ?best-score) then
      (bind ?best direct-message)
      (bind ?best-score ?direct))
   (if (> ?negotiation ?best-score) then
      (bind ?best negotiation)
      (bind ?best-score ?negotiation))
   (return ?best))

(deffunction print-divider ()
   (printout t ?*line* crlf))

(deffunction print-problem ()
   (print-divider)
   (printout t "INPUT PROBLEM" crlf)
   (print-divider)
   (do-for-all-facts ((?p problem)) TRUE
      (printout t "Name: " ?p:name crlf)
      (printout t "Environment: " ?p:environment crlf)
      (printout t "Agent count: " ?p:agent-count crlf)
      (printout t "Coordination requirement: " ?p:coordination crlf)
      (printout t "Goals: " ?p:goals crlf)
      (printout t "Communication: " ?p:communication crlf)
      (printout t "Resource conflict: " ?p:resource-conflict crlf)
      (printout t "Real-time requirement: " ?p:real-time crlf)
      (printout t "Fault tolerance: " ?p:fault-tolerance crlf)
      (printout t "Learning needed: " ?p:learning-needed crlf)
      (printout t "Human control: " ?p:human-control crlf)
      (printout t "Planning needed: " ?p:planning-needed crlf)
      (printout t "Task distribution: " ?p:task-distribution crlf)))

(deffunction print-score-table ()
   (print-divider)
   (printout t "SCORE TABLE" crlf)
   (print-divider)
   (printout t "Architecture scores:" crlf)
   (printout t "  centralized: " (sum-score architecture centralized) crlf)
   (printout t "  decentralized: " (sum-score architecture decentralized) crlf)
   (printout t "  hierarchical: " (sum-score architecture hierarchical) crlf)
   (printout t "  hybrid: " (sum-score architecture hybrid) crlf)
   (printout t "Agent type scores:" crlf)
   (printout t "  reactive: " (sum-score agent-type reactive) crlf)
   (printout t "  intelligent: " (sum-score agent-type intelligent) crlf)
   (printout t "  bdi: " (sum-score agent-type bdi) crlf)
   (printout t "  hybrid: " (sum-score agent-type hybrid) crlf)
   (printout t "  adaptive: " (sum-score agent-type adaptive) crlf)
   (printout t "Coordination scores:" crlf)
   (printout t "  cooperative: " (sum-score coordination cooperative) crlf)
   (printout t "  contract-net: " (sum-score coordination contract-net) crlf)
   (printout t "  auction: " (sum-score coordination auction) crlf)
   (printout t "  blackboard: " (sum-score coordination blackboard) crlf)
   (printout t "  direct-message: " (sum-score coordination direct-message) crlf)
   (printout t "  negotiation: " (sum-score coordination negotiation) crlf)
   (printout t "Protocol scores:" crlf)
   (printout t "  fipa-acl: " (sum-score protocol fipa-acl) crlf))

(deffunction print-recommendations ()
   (print-divider)
   (printout t "RECOMMENDATIONS" crlf)
   (print-divider)
   (do-for-all-facts ((?r recommendation)) TRUE
      (printout t "[" ?r:type "] " ?r:value " - " ?r:reason crlf)))

(deffunction print-risks ()
   (print-divider)
   (printout t "RISKS" crlf)
   (print-divider)
   (do-for-all-facts ((?r risk)) TRUE
      (printout t "[" ?r:level "] " ?r:type " - " ?r:reason crlf)))

(deffunction print-explanations ()
   (print-divider)
   (printout t "EXPLANATIONS" crlf)
   (print-divider)
   (do-for-all-facts ((?e explanation)) TRUE
      (printout t "- " ?e:text crlf)))

(deffunction print-report ()
   (printout t crlf)
   (printout t "MASArchitectExpert report" crlf)
   (print-problem)
   (print-score-table)
   (print-divider)
   (printout t "FINAL DECISION" crlf)
   (print-divider)
   (printout t "Recommended architecture: " (best-architecture) crlf)
   (printout t "Recommended agent type: " (best-agent-type) crlf)
   (printout t "Recommended coordination: " (best-coordination) crlf)
   (print-recommendations)
   (print-risks)
   (print-explanations)
   (print-divider)
   (printout t "End of report" crlf))

;;; -----------------------------
;;; Rules: architecture selection
;;; -----------------------------

(defrule R01_high_fault_tolerance_decentralized
   (problem (fault-tolerance high))
   (not (fired (name R01)))
=>
   (assert (score (category architecture) (value decentralized) (amount 4) (source R01)))
   (assert (recommendation (type architecture) (value decentralized) (reason "High fault tolerance is better supported by decentralization.")))
   (assert (fired (name R01))))

(defrule R02_dynamic_distributed_decentralized
   (problem (environment dynamic) (coordination distributed))
   (not (fired (name R02)))
=>
   (assert (score (category architecture) (value decentralized) (amount 3) (source R02)))
   (assert (recommendation (type architecture) (value decentralized) (reason "Dynamic distributed tasks require local decision making.")))
   (assert (fired (name R02))))

(defrule R03_full_human_control_centralized
   (problem (human-control full))
   (not (fired (name R03)))
=>
   (assert (score (category architecture) (value centralized) (amount 4) (source R03)))
   (assert (recommendation (type architecture) (value centralized) (reason "Full human control is easier in a centralized architecture.")))
   (assert (fired (name R03))))

(defrule R04_few_agents_full_control_centralized
   (problem (agent-count few) (human-control full))
   (not (fired (name R04)))
=>
   (assert (score (category architecture) (value centralized) (amount 2) (source R04)))
   (assert (recommendation (type architecture) (value centralized) (reason "A small system with full control does not require complex distribution.")))
   (assert (fired (name R04))))

(defrule R05_many_agents_high_distribution_hierarchical
   (problem (agent-count many) (task-distribution high))
   (not (fired (name R05)))
=>
   (assert (score (category architecture) (value hierarchical) (amount 4) (source R05)))
   (assert (recommendation (type architecture) (value hierarchical) (reason "Large task distribution can be organized through levels and groups.")))
   (assert (fired (name R05))))

(defrule R06_mixed_coordination_hybrid
   (problem (coordination mixed))
   (not (fired (name R06)))
=>
   (assert (score (category architecture) (value hybrid) (amount 3) (source R06)))
   (assert (recommendation (type architecture) (value hybrid) (reason "Mixed coordination requires a combination of architectural approaches.")))
   (assert (fired (name R06))))

(defrule R07_mixed_goals_hybrid
   (problem (goals mixed))
   (not (fired (name R07)))
=>
   (assert (score (category architecture) (value hybrid) (amount 3) (source R07)))
   (assert (recommendation (type architecture) (value hybrid) (reason "Mixed goals combine cooperative and competitive behaviour.")))
   (assert (fired (name R07))))

(defrule R08_many_agents_high_fault_tolerance_decentralized
   (problem (agent-count many) (fault-tolerance high))
   (not (fired (name R08)))
=>
   (assert (score (category architecture) (value decentralized) (amount 2) (source R08)))
   (assert (recommendation (type architecture) (value decentralized) (reason "Many agents and high fault tolerance reduce dependency on one node.")))
   (assert (fired (name R08))))

;;; -----------------------------
;;; Rules: agent type selection
;;; -----------------------------

(defrule R09_dynamic_real_time_reactive
   (problem (environment dynamic) (real-time yes))
   (not (fired (name R09)))
=>
   (assert (score (category agent-type) (value reactive) (amount 4) (source R09)))
   (assert (recommendation (type agent-type) (value reactive) (reason "Dynamic real-time environments require fast reactions.")))
   (assert (fired (name R09))))

(defrule R10_planning_intelligent
   (problem (planning-needed yes))
   (not (fired (name R10)))
=>
   (assert (score (category agent-type) (value intelligent) (amount 4) (source R10)))
   (assert (recommendation (type agent-type) (value intelligent) (reason "Planning requires internal reasoning and goal analysis.")))
   (assert (fired (name R10))))

(defrule R11_individual_goals_planning_bdi
   (problem (goals individual) (planning-needed yes))
   (not (fired (name R11)))
=>
   (assert (score (category agent-type) (value bdi) (amount 4) (source R11)))
   (assert (recommendation (type agent-type) (value bdi) (reason "Individual goals and planning match the BDI model.")))
   (assert (fired (name R11))))

(defrule R12_real_time_planning_hybrid_agent
   (problem (real-time yes) (planning-needed yes))
   (not (fired (name R12)))
=>
   (assert (score (category agent-type) (value hybrid) (amount 4) (source R12)))
   (assert (recommendation (type agent-type) (value hybrid) (reason "The system needs both quick reactions and planning.")))
   (assert (fired (name R12))))

(defrule R13_learning_adaptive
   (problem (learning-needed yes))
   (not (fired (name R13)))
=>
   (assert (score (category agent-type) (value adaptive) (amount 5) (source R13)))
   (assert (recommendation (type agent-type) (value adaptive) (reason "Learning requirement indicates adaptive agent behaviour.")))
   (assert (fired (name R13))))

(defrule R14_static_few_no_learning_reactive
   (problem (environment static) (agent-count few) (learning-needed no))
   (not (fired (name R14)))
=>
   (assert (score (category agent-type) (value reactive) (amount 2) (source R14)))
   (assert (recommendation (type agent-type) (value reactive) (reason "A simple stable environment can use reactive agents.")))
   (assert (fired (name R14))))

;;; -----------------------------
;;; Rules: coordination and communication
;;; -----------------------------

(defrule R15_common_goals_cooperative
   (problem (goals common))
   (not (fired (name R15)))
=>
   (assert (score (category coordination) (value cooperative) (amount 3) (source R15)))
   (assert (recommendation (type coordination) (value cooperative) (reason "Common goals require cooperative coordination.")))
   (assert (fired (name R15))))

(defrule R16_high_task_distribution_contract_net
   (problem (task-distribution high))
   (not (fired (name R16)))
=>
   (assert (score (category coordination) (value contract-net) (amount 4) (source R16)))
   (assert (recommendation (type coordination) (value contract-net) (reason "Contract net protocol is suitable for task allocation.")))
   (assert (fired (name R16))))

(defrule R17_resource_conflict_auction
   (problem (resource-conflict yes))
   (not (fired (name R17)))
=>
   (assert (score (category coordination) (value auction) (amount 4) (source R17)))
   (assert (recommendation (type coordination) (value auction) (reason "Resource conflicts can be resolved by auction mechanisms.")))
   (assert (fired (name R17))))

(defrule R18_individual_resource_negotiation
   (problem (goals individual) (resource-conflict yes))
   (not (fired (name R18)))
=>
   (assert (score (category coordination) (value negotiation) (amount 4) (source R18)))
   (assert (score (category coordination) (value auction) (amount 2) (source R18)))
   (assert (recommendation (type coordination) (value negotiation) (reason "Agents with individual goals need negotiation when resources conflict.")))
   (assert (fired (name R18))))

(defrule R19_many_intensive_distributed_blackboard
   (problem (agent-count many) (communication intensive) (coordination distributed))
   (not (fired (name R19)))
=>
   (assert (score (category coordination) (value blackboard) (amount 3) (source R19)))
   (assert (recommendation (type coordination) (value blackboard) (reason "Blackboard coordination can reduce direct pairwise communication.")))
   (assert (fired (name R19))))

(defrule R20_few_required_direct_message
   (problem (agent-count few) (communication required))
   (not (fired (name R20)))
=>
   (assert (score (category coordination) (value direct-message) (amount 3) (source R20)))
   (assert (recommendation (type coordination) (value direct-message) (reason "Few agents can exchange messages directly.")))
   (assert (fired (name R20))))

(defrule R21_required_or_intensive_fipa_acl
   (problem (communication required|intensive))
   (not (fired (name R21)))
=>
   (assert (score (category protocol) (value fipa-acl) (amount 3) (source R21)))
   (assert (recommendation (type communication-protocol) (value fipa-acl) (reason "Required communication should use a standardized message protocol.")))
   (assert (fired (name R21))))

;;; -----------------------------
;;; Rules: risk detection
;;; -----------------------------

(defrule R22_many_intensive_communication_overload
   (problem (agent-count many) (communication intensive))
   (not (fired (name R22)))
=>
   (assert (risk (type communication-overload) (level high) (reason "Many agents with intensive communication can overload channels.")))
   (assert (fired (name R22))))

(defrule R23_resource_conflict_deadlock
   (problem (resource-conflict yes))
   (not (fired (name R23)))
=>
   (assert (risk (type resource-deadlock) (level medium) (reason "Shared resource conflicts can lead to deadlock or waiting cycles.")))
   (assert (fired (name R23))))

(defrule R24_full_control_high_fault_single_point
   (problem (human-control full) (fault-tolerance high))
   (not (fired (name R24)))
=>
   (assert (risk (type single-point-of-failure) (level high) (reason "Central control conflicts with high fault tolerance.")))
   (assert (fired (name R24))))

(defrule R25_dynamic_no_realtime_stale_decision
   (problem (environment dynamic) (real-time no))
   (not (fired (name R25)))
=>
   (assert (risk (type stale-decision) (level high) (reason "Dynamic environment without real-time reaction can make decisions obsolete.")))
   (assert (fired (name R25))))

(defrule R26_individual_resource_conflict_behaviour
   (problem (goals individual) (resource-conflict yes))
   (not (fired (name R26)))
=>
   (assert (risk (type conflict-behaviour) (level high) (reason "Individual goals and resource conflicts increase behavioural conflicts.")))
   (assert (fired (name R26))))

;;; -----------------------------
;;; Rules: risk mitigation recommendations
;;; -----------------------------

(defrule R27_mitigate_communication_overload
   (risk (type communication-overload))
   (not (fired (name R27)))
=>
   (assert (recommendation (type mitigation) (value agent-groups) (reason "Group agents into local clusters to reduce communication load.")))
   (assert (fired (name R27))))

(defrule R28_mitigate_resource_deadlock
   (risk (type resource-deadlock))
   (not (fired (name R28)))
=>
   (assert (recommendation (type mitigation) (value negotiation-protocol) (reason "Use negotiation rules and priorities for shared resources.")))
   (assert (fired (name R28))))

(defrule R29_mitigate_single_point_of_failure
   (risk (type single-point-of-failure))
   (not (fired (name R29)))
=>
   (assert (recommendation (type mitigation) (value backup-coordinator) (reason "Introduce a backup coordinator or replicate the control node.")))
   (assert (fired (name R29))))

(defrule R30_dynamic_distributed_local_decision
   (problem (environment dynamic) (coordination distributed))
   (not (fired (name R30)))
=>
   (assert (recommendation (type mitigation) (value local-decision-making) (reason "Agents should make local decisions when the environment changes quickly.")))
   (assert (fired (name R30))))

(defrule R31_complex_behaviour_hybrid_agent_architecture
   (or
      (problem (learning-needed yes) (planning-needed yes))
      (problem (real-time yes) (planning-needed yes)))
   (not (fired (name R31)))
=>
   (assert (score (category agent-type) (value hybrid) (amount 2) (source R31)))
   (assert (recommendation (type agent-type) (value hybrid-agent-architecture) (reason "Complex behaviour combines learning, planning and reactive execution.")))
   (assert (fired (name R31))))

;;; -----------------------------
;;; Rules: explanations
;;; -----------------------------

(defrule R32_general_explanation
   (problem)
   (not (fired (name R32)))
=>
   (assert (explanation (text "The system compares the problem characteristics with knowledge-base rules and accumulates weighted scores.")))
   (assert (fired (name R32))))

(defrule R33_score_explanation
   (problem)
   (not (fired (name R33)))
=>
   (assert (explanation (text "The final architecture, agent type and coordination method are selected by maximum accumulated score.")))
   (assert (fired (name R33))))

(defrule R34_risk_explanation
   (problem)
   (not (fired (name R34)))
=>
   (assert (explanation (text "Risk facts explain weak points of the selected configuration and trigger mitigation recommendations.")))
   (assert (fired (name R34))))
