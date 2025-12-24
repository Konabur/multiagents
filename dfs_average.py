import asyncio
import random
import json
from spade.agent import Agent
from spade.behaviour import CyclicBehaviour
from spade.message import Message

from draw_graph import draw_graph, wait
from random_graph import random_connected_graph

NUM_AGENTS = 10
PRINT_AFTER = 25  # через сколько тиков печатать is_alive


class DFSAgent(Agent):
    class DFSBehaviour(CyclicBehaviour):
        async def run(self):
            self.agent: DFSAgent
            msg = await self.receive(timeout=5)
            if not msg:
                return

            token = json.loads(msg.body)
            jid = str(self.agent.jid)

            if jid not in token["visited"]:
                token["visited"].append(jid)
                token["sum"] += self.agent.value
                token["count"] += 1

                self.agent.parent = msg.sender
                self.agent.next_child = 0

            while self.agent.next_child < len(self.agent.neighbors):
                nbr = self.agent.neighbors[self.agent.next_child]
                self.agent.next_child += 1

                if nbr not in token["visited"]:
                    await self.send(
                        Message(
                            to=nbr,
                            body=json.dumps(token)
                        )
                    )
                    return

            if self.agent.jid == self.agent.parent:
                # ROOT
                avg = token["sum"] / token["count"]
                print(f"\nDFS среднее = {avg}\n")
            else:
                await self.send(
                    Message(
                        to=self.agent.parent,
                        body=json.dumps(token)
                    )
                )

            await self.agent.stop()

    async def setup(self):
        self.value = random.randint(0, 100)
        self.neighbors: list[str] = []
        self.parent = None
        self.next_child = 0

        print(f"{self.jid} значение = {self.value}")
        self.add_behaviour(self.DFSBehaviour())


async def main():
    global root
    graph = random_connected_graph(NUM_AGENTS)


    print("Граф:")
    for k, v in graph.items():
        print(f"{k}: {v}")

    agents: list[DFSAgent] = []

    for i in range(NUM_AGENTS):
        agent = DFSAgent(f"agent{i}@localhost", "password")
        await agent.start()
        agents.append(agent)

    values = [a.value for a in agents]
    draw_graph(graph, dict(enumerate(values)))

    # назначаем соседей
    for i, agent in enumerate(agents):
        agent.neighbors = [
            str(agents[j].jid) for j in graph[i]
        ]

    real_avg = sum(values) / NUM_AGENTS
    print(f"\nРЕАЛЬНОЕ среднее = {real_avg}\n")

    root = agents[0]
    token = {
        "sum": 0,
        "count": 0,
        "visited": [],
    }

    await root.behaviours[0].send(
        Message(
            to=str(root.jid),
            body=json.dumps(token)
        )
    )

    t = 0
    while any(a.is_alive() for a in agents):
        t += 1
        if t % PRINT_AFTER == 0:
            print(
                {a.name: a.is_alive() for a in agents}
            )
        await asyncio.sleep(0.2)

    print("\nВсе агенты завершены.")


if __name__ == "__main__":
    asyncio.run(main())
    wait()
