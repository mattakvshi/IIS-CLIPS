;;; Scenario 2. Distributed sensor monitoring.

(deffacts scenario_2_sensor_monitoring
   (problem
      (name sensor_monitoring)
      (environment dynamic)
      (agent-count many)
      (coordination distributed)
      (goals common)
      (communication intensive)
      (resource-conflict no)
      (real-time yes)
      (fault-tolerance high)
      (learning-needed useful)
      (human-control partial)
      (planning-needed no)
      (task-distribution medium)))
