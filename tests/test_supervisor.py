import pytest
from unittest.mock import patch, MagicMock


def test_supervisor_creates_executor():
    with patch("supervisor.supervisor_agent.ChatGroq") as MockLLM, \
         patch("supervisor.supervisor_agent.create_phase1_agent") as m1, \
         patch("supervisor.supervisor_agent.create_phase2_agent") as m2, \
         patch("supervisor.supervisor_agent.create_phase3_agent") as m3, \
         patch("supervisor.supervisor_agent.create_phase4_agent") as m4, \
         patch("supervisor.supervisor_agent.create_phase5_agent") as m5, \
         patch("supervisor.supervisor_agent.read_memory", return_value="test"), \
         patch("supervisor.supervisor_agent.load_phase_status", return_value={}):
        MockLLM.return_value = MagicMock()
        for m in [m1, m2, m3, m4, m5]:
            mock_exec = MagicMock()
            mock_exec.invoke.return_value = {"output": "test"}
            m.return_value = mock_exec
        from supervisor.supervisor_agent import create_supervisor
        supervisor = create_supervisor()
        assert supervisor is not None
        assert callable(supervisor.invoke)


def test_supervisor_has_five_tools():
    with patch("supervisor.supervisor_agent.ChatGroq") as MockLLM, \
         patch("supervisor.supervisor_agent.create_phase1_agent") as m1, \
         patch("supervisor.supervisor_agent.create_phase2_agent") as m2, \
         patch("supervisor.supervisor_agent.create_phase3_agent") as m3, \
         patch("supervisor.supervisor_agent.create_phase4_agent") as m4, \
         patch("supervisor.supervisor_agent.create_phase5_agent") as m5, \
         patch("supervisor.supervisor_agent.read_memory", return_value="test"), \
         patch("supervisor.supervisor_agent.load_phase_status", return_value={}):
        MockLLM.return_value = MagicMock()
        for m in [m1, m2, m3, m4, m5]:
            mock_exec = MagicMock()
            mock_exec.invoke.return_value = {"output": "test"}
            m.return_value = mock_exec
        from supervisor.supervisor_agent import create_supervisor
        supervisor = create_supervisor()
        assert len(supervisor.tools) == 5
        tool_names = {t.name for t in supervisor.tools}
        assert tool_names == {"legal_awareness", "logistics_planning", "health_preparation", "collaborator_comms", "language_learning"}
