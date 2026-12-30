# Preview payload schema

Pass this JSON object to `scripts/render.py` as a file path or over stdin (`-`). Every text string is rendered verbatim.

## Top-level object

| Field | Type | Required | Purpose |
|---|---|---|---|
| `posts` | array | Yes | One or more post objects to preview (shown as tabs with a Stack-all toggle when 2 or more) |
| `slug` | string | No | Short slug for the output filename (`<date>-<slug>.html`); defaults to joined platform names |
| `stacked` | boolean | No | Start in stacked comparison mode instead of tabbed view (default `false`) |
| `profiles` | object | No | Optional runtime profile map keyed by platform (`twitter`, `linkedin`, or another Buffer service) merged under `assets/profiles.json` |

## Post object

| Field | Type | Applies to | Purpose |
|---|---|---|---|
| `platform` | string | All | `"twitter"` (or `"x"`), `"linkedin"`, or any other Buffer service name (`"bluesky"`, `"threads"`, `"instagram"`, etc.) |
| `label` | string | All | Optional tab label (defaults to `X`, `X · Thread (N)`, `LinkedIn`, `LinkedIn · Carousel`, or capitalized platform name) |
| `timestamp` | string | All | Header timestamp label (default `"Just now"`) |
| `text` | string | Single post | Exact post text, preserving blank lines, casing, emojis, and typos |
| `items` | array | X thread | Array of tweet objects (`{ text, images?, link? }`) rendered as a connected thread |
| `images` | array | All | Up to 4 images on X (1 or more on LinkedIn): string path or `{ path?, url?, alt? }` |
| `carousel` | object | LinkedIn | `{ title?, pdf: "/abs/path/deck.pdf" }` or `{ title?, slides: ["/abs/path/1.png", ...] }` |
| `link` | string, object, or `false` | X, LinkedIn | Explicit link preview URL or `{ url, title?, description?, domain?, image? }`; pass `false` to disable auto-detection from text |
| `profile` | object | All | Per-post profile override (`displayName`, `handle`, `headline`, `avatar`, `verified`, `tier`, `connection`) |
| `charLimit` | integer | Generic fallback | Custom character limit for platforms without a dedicated renderer |

## Profile precedence

For each post, `scripts/render.py` merges profile fields in this order (later wins):

1. `payload.profiles` under the platform key (for example, fresh channel fields from `buffer:list_channels`)
2. `assets/profiles.json` under the platform key (curated public handle, LinkedIn headline, and local avatars)
3. `post.profile` (explicit per-post override, such as testing `tier: "premium"`)

## Example payload

```json
{
  "slug": "mcp-gateway-launch",
  "posts": [
    {
      "platform": "twitter",
      "label": "X · Thread (2)",
      "items": [
        {
          "text": "One local gateway for 22 MCP servers, zero API keys inside any coding agent.\n\nHere is how the setup works:",
          "images": [
            { "path": "/home/petri/Desktop/Personal/Projects/my-skills/assets/mcp-gateway.png", "alt": "MCPProxy gateway architecture" }
          ]
        },
        {
          "text": "Full repo and bubblewrap sandbox script:\nhttps://github.com/Petri-Hub/my-skills"
        }
      ]
    },
    {
      "platform": "linkedin",
      "text": "No agent on my machine holds an API key.\n\nEvery MCP server runs behind one local gateway in a bubblewrap sandbox.\n\nFull breakdown in the carousel below.\n\n#mcp #ai #devops",
      "carousel": {
        "title": "MCPProxy Architecture",
        "pdf": "/home/petri/Desktop/Temporary/mcp-carousel.pdf"
      }
    }
  ]
}
```
