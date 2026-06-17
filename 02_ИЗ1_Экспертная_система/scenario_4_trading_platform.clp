;;; Scenario 4. Multi-agent trading platform.

(deffacts scenario_4_trading_platform
   (problem
      (name trading_platform)
      (environment dynamic)
      (agent-count many)
      (coordination distributed)
      (goals individual)
      (communication required)
      (resource-conflict yes)
      (real-time soft)
      (fault-tolerance medium)
      (learning-needed yes)
      (human-control none)
      (planning-needed yes)
      (task-distribution medium)))
