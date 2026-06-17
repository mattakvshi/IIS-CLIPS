;;; Scenario 1. Robotic warehouse.

(deffacts scenario_1_warehouse
   (problem
      (name warehouse_robots)
      (environment dynamic)
      (agent-count many)
      (coordination distributed)
      (goals common)
      (communication intensive)
      (resource-conflict yes)
      (real-time yes)
      (fault-tolerance high)
      (learning-needed yes)
      (human-control partial)
      (planning-needed yes)
      (task-distribution high)))
