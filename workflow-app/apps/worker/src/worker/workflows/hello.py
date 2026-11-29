import mistralai.workflows as workflows
from pydantic import BaseModel


class HelloInput(BaseModel):
    name: str


class HelloOutput(BaseModel):
    message: str


@workflows.activity()
async def hello_world(name: str) -> str:
    return f"Hello, {name}!"


@workflows.workflow.define(name="hello_workflow")
class HelloWorkflow:
    @workflows.workflow.entrypoint
    async def run(self, hello: HelloInput) -> HelloOutput:
        message = await hello_world(hello.name)
        return HelloOutput(message=message)
