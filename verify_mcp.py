"""Independent SDK interoperability check. Optional mcp package required."""
import asyncio
import json
import sys
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client

async def verify():
    params=StdioServerParameters(command=sys.executable,args=[str(Path(__file__).with_name("engineering_mcp.py"))])
    async with stdio_client(params) as (reader,writer):
        async with ClientSession(reader,writer) as client:
            print((await client.initialize()).protocolVersion)
            tools=(await client.list_tools()).tools
            assert len(tools)==4
            for name,opts in [('baseline',{}),('history',{'query':'timeout'}),('impact',{'node':'ST-101@3'}),('test_plan',{})]:
                result=await client.call_tool(name,{"vehicle":"ICE",**opts})
                assert not result.isError and json.loads(result.content[0].text)
                print(name,"OK")

if __name__=="__main__":
    asyncio.run(verify())
