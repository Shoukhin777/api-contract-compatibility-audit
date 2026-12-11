# API Contract Compatibility Audit

Created and owned by Shoukhin.

Compare normalized API contracts for removed operations, newly required inputs, incompatible parameter types and removed success responses.

## Usage

Python 3.10+; standard library only. Save this synthetic input as input.json:

```json
{
  "baseline": [
    {
      "path": "/items",
      "method": "GET",
      "parameters": [
        {
          "name": "limit",
          "in": "query",
          "type": "integer",
          "required": false
        }
      ],
      "success": [
        200
      ]
    }
  ],
  "candidate": [
    {
      "path": "/items",
      "method": "GET",
      "parameters": [
        {
          "name": "limit",
          "in": "query",
          "type": "integer",
          "required": false
        }
      ],
      "success": [
        200,
        204
      ]
    }
  ]
}
```

```sh
python tool.py input.json
python -m unittest -v
```

Exit 0 means the modeled gate passed or files match, 1 means findings or insufficient evidence, and 2 means invalid input.

## AI and automation integration

| Field | Details |
| --- | --- |
| Interface | CLI |
| Runtime | Python 3.10+ |
| Input | Baseline and candidate operation arrays with exact path templates, HTTP method, normalized parameters (name, location, type, required) and success HTTP status codes. |
| Output | Deterministic potential breaking-change findings and counts; exit status for the compatibility gate. |
| Limitations | Conservative normalized contract comparison, not a full OpenAPI parser or semantic compatibility proof. Does not infer renamed operations, request bodies beyond declared parameters, response payload schemas, authentication, server behavior or type widening. |

Use synthetic or authorized inputs. Read the source and examples before integrating. No execution permission or external search ranking is implied.

Machine-readable discovery: [project-metadata.json](project-metadata.json), [llms.txt](llms.txt).

## Search topics

#Api #Compatibility #ContractTesting #ReleaseEngineering #Devops #Python #UnlimitedbdLabs #Automation #OpenSource #OfflineTools

## License
MIT. See LICENSE.
