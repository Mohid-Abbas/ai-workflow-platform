import json
from graphlib import TopologicalSorter
from pathlib import Path

import pytest

templates = Path(__file__).resolve().parents[2] / "n8n_workflows"


@pytest.mark.parametrize(
    ("filename", "trigger"),
    [
        ("gmail_to_slack", "gmailTrigger"),
        ("notion_to_sheets", "notionTrigger"),
        ("webhook_trigger", "webhook"),
        ("error_handling_template", "manualTrigger"),
    ],
)
def test_template_graph(filename, trigger):
    document = json.loads((templates / f"{filename}.json").read_text(encoding="utf-8"))
    nodes = {node["name"]: node for node in document["nodes"]}
    assert len(nodes) == len(document["nodes"])
    graph = TopologicalSorter()
    destinations = set()
    for name, outputs in document["connections"].items():
        assert name in nodes
        for branch in outputs["main"]:
            for edge in branch:
                assert edge["node"] in nodes
                destinations.add(edge["node"])
                graph.add(edge["node"], name)

    # An unbounded back edge used to retry the failing request forever.
    graph.prepare()
    (root,) = nodes.keys() - destinations
    assert nodes[root]["type"] == f"n8n-nodes-base.{trigger}"
    if trigger == "webhook":
        assert nodes[root]["parameters"]["httpMethod"] == "POST"
    if trigger == "manualTrigger":
        request = nodes["HTTP Request"]
        assert request["retryOnFail"] and request["maxTries"] == 3
        assert request["onError"] == "continueErrorOutput"
        success, error = document["connections"]["HTTP Request"]["main"]
        assert not success and error[0]["node"] == "Send Email Alert"
