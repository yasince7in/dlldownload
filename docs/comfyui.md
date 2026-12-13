# ComfyUI adapter

Install and start ComfyUI locally on port 8188. Install a compatible image or video model and its required nodes. Export a trusted workflow in API format. Only submit workflows you have inspected; custom nodes can execute code on your machine.

Run `python comfy_adapter.py workflow.json --node 6 --prompt 'Your scene description'`, replacing 6 with the actual positive CLIPTextEncode node ID.

The adapter queues a job and prints its ID. It does not bundle models, retrieve finished outputs, or enforce visual character consistency. Video support depends entirely on the supplied workflow and installed models. No cloud API is called.
