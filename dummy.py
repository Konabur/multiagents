import random
import asyncio
from spade.agent import Agent
from spade.behaviour import OneShotBehaviour, CyclicBehaviour
from spade.message import Message

NUM_AGENTS = 5


class NumberAgent(Agent):
    class SendNumberBehaviour(OneShotBehaviour):
        async def run(self):
            if not self.agent:
                return 
            msg = Message(
                to="supervisor@localhost",
                body=str(self.agent.number)
            )
            await self.send(msg)
            print(f"Агент {self.agent.jid} отправил число {self.agent.number}")

            await self.agent.stop()

    async def setup(self):
        self.number = random.randint(0, 100)
        self.add_behaviour(self.SendNumberBehaviour())


class SupervisorAgent(Agent):
    class ReceiveBehaviour(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=5)
            if not msg or not self.agent or not msg.body:
                return
            

            value = float(msg.body)
            self.agent.values.append(value)
            print(f"Супервизор получил {value}")

            if len(self.agent.values) == NUM_AGENTS:
                avg = sum(self.agent.values) / NUM_AGENTS
                print(f"\nСРЕДНЕЕ ЗНАЧЕНИЕ = {avg}\n")

                self.agent.done.set()
                await self.agent.stop()

    async def setup(self):
        self.values = []
        self.done = asyncio.Event()
        self.add_behaviour(self.ReceiveBehaviour())


async def main():
    supervisor = SupervisorAgent("supervisor@localhost", "password")
    await supervisor.start()

    agents: list[NumberAgent] = []
    for i in range(NUM_AGENTS):
        agent = NumberAgent(f"agent{i}@localhost", "password")
        await agent.start()
        agents.append(agent)

    # ждём, пока супервизор закончит
    await supervisor.done.wait()

    # дополнительная очистка (без await!)
    for agent in agents:
        if agent.is_alive():
            await agent.stop()

    if supervisor.is_alive():
        await supervisor.stop()


if __name__ == "__main__":
    asyncio.run(main())
