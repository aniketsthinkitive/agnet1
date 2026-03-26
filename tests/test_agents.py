import pytest
from unittest.mock import patch, MagicMock


def test_phase1_agent_creates_executor():
    from agents.phase1_legal import create_phase1_agent
    with patch("agents.phase1_legal.ChatGroq") as MockLLM:
        MockLLM.return_value = MagicMock()
        agent_executor = create_phase1_agent()
        assert agent_executor is not None
        assert hasattr(agent_executor, "invoke")
        assert len(agent_executor.tools) == 4


def test_phase2_agent_creates_executor():
    from agents.phase2_logistics import create_phase2_agent
    with patch("agents.phase2_logistics.ChatGroq") as MockLLM:
        MockLLM.return_value = MagicMock()
        agent_executor = create_phase2_agent()
        assert agent_executor is not None
        assert len(agent_executor.tools) == 6


def test_phase3_agent_creates_executor():
    from agents.phase3_health import create_phase3_agent
    with patch("agents.phase3_health.ChatGroq") as MockLLM:
        MockLLM.return_value = MagicMock()
        agent_executor = create_phase3_agent()
        assert agent_executor is not None
        assert len(agent_executor.tools) == 2


def test_phase4_agent_creates_executor():
    from agents.phase4_comms import create_phase4_agent
    with patch("agents.phase4_comms.ChatGroq") as MockLLM:
        MockLLM.return_value = MagicMock()
        agent_executor = create_phase4_agent()
        assert agent_executor is not None
        assert len(agent_executor.tools) == 6


def test_phase5_agent_creates_executor():
    from agents.phase5_language import create_phase5_agent
    with patch("agents.phase5_language.ChatGroq") as MockLLM:
        MockLLM.return_value = MagicMock()
        agent_executor = create_phase5_agent()
        assert agent_executor is not None
        assert len(agent_executor.tools) == 9
