# Tool Definitions and Schemas

This document provides comprehensive definitions for all tools used in the therapeutic-sound-space-design skill, including schemas, execution handlers, and usage examples.

## Overview

Tools are the primary mechanism for agents to interact with external systems, fetch data, and perform operations. Each tool is defined with:
- **Schema**: Input/output JSON schemas
- **Handler**: Execution logic
- **Validation**: Input validation rules
- **Error Handling**: Error responses

## Tool Categories

### 1. Web Tools

#### WebSearch Tool

Searches the web for current information and recent developments.

**Schema**:

```json
{
  "name": "WebSearch",
  "description": "Search the web for current information on therapeutic sound space design topics",
  "input_schema": {
    "type": "object",
    "properties": {
      "query": {
        "type": "string",
        "description": "Search query string",
        "minLength": 2,
        "maxLength": 500
      },
      "max_results": {
        "type": "integer",
        "description": "Maximum number of results to return",
        "default": 10,
        "minimum": 1,
        "maximum": 50
      },
      "search_domain": {
        "type": "string",
        "description": "Specific domain to search (optional)"
      }
    },
    "required": ["query"]
  },
  "output_schema": {
    "type": "object",
    "properties": {
      "results": {
        "type": "array",
        "items": {
          "type": "object",
          "properties": {
            "title": {"type": "string"},
            "url": {"type": "string", "format": "uri"},
            "snippet": {"type": "string"},
            "source": {"type": "string"},
            "date": {"type": "string", "format": "date-time"}
          }
        }
      },
      "total_results": {"type": "integer"},
      "search_time_ms": {"type": "integer"}
    }
  }
}
```

**Execution Handler**:

```python
def execute_web_search(query: str, max_results: int = 10, search_domain: str = None) -> dict:
    """
    Execute web search with circuit breaker protection.

    Args:
        query: Search query string
        max_results: Maximum results to return
        search_domain: Optional domain filter

    Returns:
        Search results with metadata
    """
    # Check circuit breaker
    if circuit_breaker.is_open("web_search"):
        return {
            "error": "Circuit breaker open",
            "retry_after": circuit_breaker.retry_after("web_search")
        }

    try:
        # Execute search
        results = search_engine.search(
            query=query,
            max_results=max_results,
            domain=search_domain
        )

        # Reset circuit breaker on success
        circuit_breaker.record_success("web_search")

        return {
            "results": results,
            "total_results": len(results),
            "search_time_ms": results.get("search_time")
        }

    except Exception as e:
        circuit_breaker.record_failure("web_search")
        return {
            "error": str(e),
            "retry_after": circuit_breaker.retry_after("web_search")
        }
```

**Usage Example**:

```python
# Search for recent music therapy research
results = WebSearch(
    query="music therapy anxiety 2024",
    max_results=10
)
```

#### WebFetch Tool

Fetches and parses content from authoritative sources.

**Schema**:

```json
{
  "name": "WebFetch",
  "description": "Fetch and parse content from authoritative therapeutic sound sources",
  "input_schema": {
    "type": "object",
    "properties": {
      "url": {
        "type": "string",
        "description": "URL to fetch",
        "format": "uri"
      },
      "parse_as": {
        "type": "string",
        "description": "Content format to parse as",
        "enum": ["markdown", "text", "html"],
        "default": "markdown"
      },
      "timeout": {
        "type": "integer",
        "description": "Request timeout in seconds",
        "default": 30,
        "minimum": 5,
        "maximum": 120
      }
    },
    "required": ["url"]
  },
  "output_schema": {
    "type": "object",
    "properties": {
      "content": {"type": "string"},
      "title": {"type": "string"},
      "author": {"type": "string"},
      "date": {"type": "string", "format": "date-time"},
      "word_count": {"type": "integer"},
      "fetch_time_ms": {"type": "integer"}
    }
  }
}
```

**Execution Handler**:

```python
def execute_web_fetch(url: str, parse_as: str = "markdown", timeout: int = 30) -> dict:
    """
    Fetch and parse web content with error handling.

    Args:
        url: URL to fetch
        parse_as: Content format (markdown, text, html)
        timeout: Request timeout in seconds

    Returns:
        Parsed content with metadata
    """
    try:
        # Fetch content
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()

        # Parse content
        if parse_as == "markdown":
            content = parse_markdown(response.text)
        elif parse_as == "html":
            content = parse_html(response.text)
        else:
            content = response.text

        # Extract metadata
        return {
            "content": content,
            "title": extract_title(response.text),
            "author": extract_author(response.text),
            "date": extract_date(response.text),
            "word_count": len(content.split()),
            "fetch_time_ms": response.elapsed.total_seconds() * 1000
        }

    except requests.Timeout:
        return {"error": "Request timeout", "timeout_seconds": timeout}
    except requests.HTTPError as e:
        return {"error": f"HTTP error: {e.response.status_code}"}
    except Exception as e:
        return {"error": str(e)}
```

**Usage Example**:

```python
# Fetch AMTA standards document
content = WebFetch(
    url="https://www.musictherapy.org/standards",
    parse_as="markdown"
)
```

### 2. File Tools

#### Read Tool

Reads files from the filesystem.

**Schema**:

```json
{
  "name": "Read",
  "description": "Read file contents from the filesystem",
  "input_schema": {
    "type": "object",
    "properties": {
      "file_path": {
        "type": "string",
        "description": "Absolute path to file"
      },
      "encoding": {
        "type": "string",
        "description": "File encoding",
        "default": "utf-8"
      },
      "offset": {
        "type": "integer",
        "description": "Starting line number (0-indexed)",
        "default": 0
      },
      "limit": {
        "type": "integer",
        "description": "Maximum number of lines to read",
        "default": 2000
      }
    },
    "required": ["file_path"]
  },
  "output_schema": {
    "type": "object",
    "properties": {
      "content": {"type": "string"},
      "lines_read": {"type": "integer"},
      "total_lines": {"type": "integer"},
      "encoding": {"type": "string"}
    }
  }
}
```

**Execution Handler**:

```python
def execute_read(file_path: str, encoding: str = "utf-8", offset: int = 0, limit: int = 2000) -> dict:
    """
    Read file with safety checks.

    Args:
        file_path: Absolute path to file
        encoding: File encoding
        offset: Starting line number
        limit: Maximum lines to read

    Returns:
        File content with metadata
    """
    try:
        # Safety check
        if not is_safe_path(file_path):
            return {"error": "Unsafe file path"}

        # Read file
        with open(file_path, 'r', encoding=encoding) as f:
            lines = f.readlines()[offset:offset + limit]

        return {
            "content": ''.join(lines),
            "lines_read": len(lines),
            "total_lines": len(lines),
            "encoding": encoding
        }

    except FileNotFoundError:
        return {"error": "File not found"}
    except PermissionError:
        return {"error": "Permission denied"}
    except Exception as e:
        return {"error": str(e)}
```

#### Write Tool

Writes content to files.

**Schema**:

```json
{
  "name": "Write",
  "description": "Write content to files",
  "input_schema": {
    "type": "object",
    "properties": {
      "file_path": {
        "type": "string",
        "description": "Absolute path to file"
      },
      "content": {
        "type": "string",
        "description": "Content to write"
      },
      "encoding": {
        "type": "string",
        "description": "File encoding",
        "default": "utf-8"
      },
      "mode": {
        "type": "string",
        "description": "Write mode",
        "enum": ["overwrite", "append"],
        "default": "overwrite"
      }
    },
    "required": ["file_path", "content"]
  },
  "output_schema": {
    "type": "object",
    "properties": {
      "bytes_written": {"type": "integer"},
      "file_path": {"type": "string"},
      "success": {"type": "boolean"}
    }
  }
}
```

**Execution Handler**:

```python
def execute_write(file_path: str, content: str, encoding: str = "utf-8", mode: str = "overwrite") -> dict:
    """
    Write content to file with safety checks.

    Args:
        file_path: Absolute path to file
        content: Content to write
        encoding: File encoding
        mode: Write mode (overwrite or append)

    Returns:
        Write result with metadata
    """
    try:
        # Safety check
        if not is_safe_path(file_path):
            return {"error": "Unsafe file path"}

        # Create directory if needed
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        # Write file
        write_mode = 'w' if mode == "overwrite" else 'a'
        with open(file_path, write_mode, encoding=encoding) as f:
            f.write(content)

        return {
            "bytes_written": len(content.encode(encoding)),
            "file_path": file_path,
            "success": True
        }

    except PermissionError:
        return {"error": "Permission denied", "success": False}
    except Exception as e:
        return {"error": str(e), "success": False}
```

### 3. Knowledge Base Tools

#### KnowledgeQuery Tool

Queries the SECOND-KNOWLEDGE-BRAIN.md for relevant information.

**Schema**:

```json
{
  "name": "KnowledgeQuery",
  "description": "Query the knowledge base for relevant domain information",
  "input_schema": {
    "type": "object",
    "properties": {
      "query": {
        "type": "string",
        "description": "Search query for knowledge base"
      },
      "section": {
        "type": "string",
        "description": "Specific section to search (optional)",
        "enum": [
          "therapeutic_goals",
          "room_acoustics",
          "spatial_audio",
          "outcome_measurement",
          "evidence_hierarchy",
          "research",
          "safety"
        ]
      },
      "max_results": {
        "type": "integer",
        "description": "Maximum results to return",
        "default": 5,
        "minimum": 1,
        "maximum": 20
      },
      "tier_filter": {
        "type": "array",
        "description": "Filter by evidence tiers",
        "items": {
          "type": "integer",
          "minimum": 1,
          "maximum": 4
        }
      }
    },
    "required": ["query"]
  },
  "output_schema": {
    "type": "object",
    "properties": {
      "results": {
        "type": "array",
        "items": {
          "type": "object",
          "properties": {
            "content": {"type": "string"},
            "section": {"type": "string"},
            "tier": {"type": "integer"},
            "relevance_score": {"type": "number"},
            "citation": {"type": "string"}
          }
        }
      },
      "total_results": {"type": "integer"},
      "coverage_rating": {"type": "string"}
    }
  }
}
```

**Execution Handler**:

```python
def execute_knowledge_query(query: str, section: str = None, max_results: int = 5, tier_filter: list = None) -> dict:
    """
    Query knowledge base with relevance scoring.

    Args:
        query: Search query
        section: Optional section filter
        max_results: Maximum results
        tier_filter: Optional tier filter

    Returns:
        Relevant knowledge entries with metadata
    """
    try:
        # Load knowledge base
        kb = load_knowledge_base()

        # Search for relevant entries
        results = kb.search(
            query=query,
            section=section,
            tier_filter=tier_filter
        )

        # Score and rank results
        scored_results = rank_results(results, query)

        # Calculate coverage rating
        coverage = calculate_coverage(query, scored_results)

        return {
            "results": scored_results[:max_results],
            "total_results": len(scored_results),
            "coverage_rating": coverage
        }

    except Exception as e:
        return {"error": str(e)}
```

#### KnowledgeUpdate Tool

Updates the knowledge base with new entries.

**Schema**:

```json
{
  "name": "KnowledgeUpdate",
  "description": "Update the knowledge base with new entries",
  "input_schema": {
    "type": "object",
    "properties": {
      "entries": {
        "type": "array",
        "items": {
          "type": "object",
          "properties": {
            "section": {"type": "string"},
            "content": {"type": "string"},
            "tier": {"type": "integer", "minimum": 1, "maximum": 4},
            "source": {"type": "string"},
            "date": {"type": "string", "format": "date-time"}
          },
          "required": ["section", "content", "tier", "source"]
        }
      },
      "dedup_strategy": {
        "type": "string",
        "description": "Deduplication strategy",
        "enum": ["skip", "update", "append"],
        "default": "skip"
      }
    },
    "required": ["entries"]
  },
  "output_schema": {
    "type": "object",
    "properties": {
      "added": {"type": "integer"},
      "updated": {"type": "integer"},
      "skipped": {"type": "integer"},
      "errors": {"type": "array"}
    }
  }
}
```

**Execution Handler**:

```python
def execute_knowledge_update(entries: list, dedup_strategy: str = "skip") -> dict:
    """
    Update knowledge base with deduplication.

    Args:
        entries: Entries to add
        dedup_strategy: How to handle duplicates

    Returns:
        Update statistics
    """
    added = updated = skipped = 0
    errors = []

    for entry in entries:
        try:
            # Check for duplicates
            if is_duplicate(entry):
                if dedup_strategy == "skip":
                    skipped += 1
                    continue
                elif dedup_strategy == "update":
                    update_entry(entry)
                    updated += 1
                    continue

            # Add new entry
            add_entry(entry)
            added += 1

        except Exception as e:
            errors.append(str(e))

    return {
        "added": added,
        "updated": updated,
        "skipped": skipped,
        "errors": errors
    }
```

### 4. State Management Tools

#### StateGet Tool

Retrieves session state.

**Schema**:

```json
{
  "name": "StateGet",
  "description": "Retrieve session state",
  "input_schema": {
    "type": "object",
    "properties": {
      "session_id": {
        "type": "string",
        "description": "Session identifier"
      },
      "keys": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Specific keys to retrieve (optional)"
      }
    },
    "required": ["session_id"]
  },
  "output_schema": {
    "type": "object",
    "properties": {
      "state": {"type": "object"},
      "exists": {"type": "boolean"},
      "age_seconds": {"type": "integer"}
    }
  }
}
```

**Execution Handler**:

```python
def execute_state_get(session_id: str, keys: list = None) -> dict:
    """
    Retrieve session state with optional key filtering.

    Args:
        session_id: Session identifier
        keys: Optional keys to retrieve

    Returns:
        Session state with metadata
    """
    try:
        state = state_manager.load(session_id)

        if not state:
            return {
                "state": None,
                "exists": False,
                "age_seconds": None
            }

        # Filter keys if specified
        if keys:
            state = {k: state.get(k) for k in keys}

        # Calculate age
        age = (datetime.utcnow() - parse_datetime(state.get("start_time"))).total_seconds()

        return {
            "state": state,
            "exists": True,
            "age_seconds": int(age)
        }

    except Exception as e:
        return {"error": str(e)}
```

#### StateSet Tool

Updates session state.

**Schema**:

```json
{
  "name": "StateSet",
  "description": "Update session state",
  "input_schema": {
    "type": "object",
    "properties": {
      "session_id": {
        "type": "string",
        "description": "Session identifier"
      },
      "updates": {
        "type": "object",
        "description": "Key-value pairs to update"
      },
      "merge_strategy": {
        "type": "string",
        "description": "How to merge updates",
        "enum": ["merge", "replace"],
        "default": "merge"
      }
    },
    "required": ["session_id", "updates"]
  },
  "output_schema": {
    "type": "object",
    "properties": {
      "success": {"type": "boolean"},
      "keys_updated": {"type": "array"},
      "state": {"type": "object"}
    }
  }
}
```

**Execution Handler**:

```python
def execute_state_set(session_id: str, updates: dict, merge_strategy: str = "merge") -> dict:
    """
    Update session state with merge or replace strategy.

    Args:
        session_id: Session identifier
        updates: Key-value pairs to update
        merge_strategy: How to merge updates

    Returns:
        Update result with new state
    """
    try:
        if merge_strategy == "replace":
            state = updates
        else:
            state = state_manager.load(session_id) or {}
            state = deep_merge(state, updates)

        # Persist state
        state_manager.save(session_id, state)

        return {
            "success": True,
            "keys_updated": list(updates.keys()),
            "state": state
        }

    except Exception as e:
        return {"error": str(e), "success": False}
```

### 5. Monitoring Tools

#### HealthCheck Tool

Performs health checks on system components.

**Schema**:

```json
{
  "name": "HealthCheck",
  "description": "Perform health checks on system components",
  "input_schema": {
    "type": "object",
    "properties": {
      "checks": {
        "type": "array",
        "items": {
          "type": "string",
          "enum": [
            "disk_space",
            "memory",
            "api_connectivity",
            "state_persistence",
            "knowledge_base"
          ]
        },
        "description": "Specific checks to perform"
      },
      "timeout": {
        "type": "integer",
        "description": "Check timeout in seconds",
        "default": 10
      }
    }
  },
  "output_schema": {
    "type": "object",
    "properties": {
      "overall_status": {
        "type": "string",
        "enum": ["healthy", "degraded", "unhealthy"]
      },
      "checks": {
        "type": "array",
        "items": {
          "type": "object",
          "properties": {
            "name": {"type": "string"},
            "status": {"type": "string", "enum": ["pass", "fail", "warn"]},
            "message": {"type": "string"},
            "duration_ms": {"type": "integer"}
          }
        }
      }
    }
  }
}
```

**Execution Handler**:

```python
def execute_health_check(checks: list = None, timeout: int = 10) -> dict:
    """
    Perform health checks with timeout protection.

    Args:
        checks: List of checks to perform (all if None)
        timeout: Timeout per check

    Returns:
        Health check results
    """
    if not checks:
        checks = ["disk_space", "memory", "api_connectivity", "state_persistence", "knowledge_base"]

    results = []
    failures = 0
    warnings = 0

    for check in checks:
        try:
            result = perform_check(check, timeout)
            results.append(result)

            if result["status"] == "fail":
                failures += 1
            elif result["status"] == "warn":
                warnings += 1

        except TimeoutError:
            results.append({
                "name": check,
                "status": "fail",
                "message": "Check timeout",
                "duration_ms": timeout * 1000
            })
            failures += 1

    # Determine overall status
    if failures > 0:
        overall = "unhealthy"
    elif warnings > 0:
        overall = "degraded"
    else:
        overall = "healthy"

    return {
        "overall_status": overall,
        "checks": results
    }
```

#### MetricsExport Tool

Exports metrics in various formats.

**Schema**:

```json
{
  "name": "MetricsExport",
  "description": "Export metrics in specified format",
  "input_schema": {
    "type": "object",
    "properties": {
      "format": {
        "type": "string",
        "description": "Export format",
        "enum": ["json", "prometheus", "csv"],
        "default": "json"
      },
      "metrics": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Specific metrics to export (all if empty)"
      },
      "time_range": {
        "type": "object",
        "properties": {
          "start": {"type": "string", "format": "date-time"},
          "end": {"type": "string", "format": "date-time"}
        }
      }
    }
  },
  "output_schema": {
    "type": "object",
    "properties": {
      "format": {"type": "string"},
      "data": {"type": "string"},
      "metrics_count": {"type": "integer"}
    }
  }
}
```

**Execution Handler**:

```python
def execute_metrics_export(format: str = "json", metrics: list = None, time_range: dict = None) -> dict:
    """
    Export metrics in specified format.

    Args:
        format: Export format (json, prometheus, csv)
        metrics: Specific metrics to export
        time_range: Time range for metrics

    Returns:
        Formatted metrics data
    """
    try:
        # Fetch metrics
        metric_data = metrics_collector.fetch(
            metrics=metrics,
            start=time_range.get("start") if time_range else None,
            end=time_range.get("end") if time_range else None
        )

        # Format output
        if format == "prometheus":
            data = format_prometheus(metric_data)
        elif format == "csv":
            data = format_csv(metric_data)
        else:
            data = json.dumps(metric_data, indent=2)

        return {
            "format": format,
            "data": data,
            "metrics_count": len(metric_data)
        }

    except Exception as e:
        return {"error": str(e)}
```

## Tool Invocation

Tools can be invoked by agents through the tool executor:

```python
from tools.executor import execute_tool

# Invoke tool
result = execute_tool(
    tool_name="WebSearch",
    parameters={
        "query": "music therapy anxiety",
        "max_results": 10
    }
)

# Handle result
if "error" in result:
    logger.error(f"Tool error: {result['error']}")
else:
    process_results(result)
```

## Tool Error Handling

All tools return standardized error responses:

```json
{
  "error": "Error message",
  "error_code": "SPECIFIC_ERROR_CODE",
  "retry_after": 30,
  "context": {
    "additional": "context"
  }
}
```

## Tool Testing

Each tool has corresponding tests:

```python
def test_web_search_tool():
    result = execute_tool(
        tool_name="WebSearch",
        parameters={"query": "test query"}
    )

    assert "error" not in result
    assert "results" in result
    assert len(result["results"]) > 0
```

---

**Version**: 1.0.0 | **Last Updated**: 2026-07-27
