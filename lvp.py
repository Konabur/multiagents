import asyncio
import random
from spade.agent import Agent
from spade.behaviour import CyclicBehaviour
from spade.message import Message

from random_graph import random_connected_graph

NUM_AGENTS = 7
ALPHA = 0.25
EPS = 1e-3
MAX_ITER = 300

NEIGHBOR_MESSAGE_COST = 10

graph = random_connected_graph(NUM_AGENTS)

# max_v = float("-inf")

print("Граф:")
for k, v in graph.items():
    print(f"{k}: {v}")
    # max_v = max(len(v), max_v)

# ALPHA = 1/(1+max_v)


def noisy(x: float, strength=0.15) -> float:
    noise = random.gauss(0, strength)
    noise = max(-0.1, min(0.1, noise))
    return x * (1 + noise)


class ConsensusAgent(Agent):
    class SinkBehaviour(CyclicBehaviour):
        async def run(self):
            await self.receive(timeout=1)

    class ConsensusBehaviour(CyclicBehaviour):
        async def run(self):
            self.agent: ConsensusAgent
            agent = self.agent

            # ===== RECEIVE =====
            msg = await self.receive(timeout=1)
            if msg and msg.body:
                agent.buffer.append(float(msg.body))

            # ===== UPDATE =====
            if agent.buffer:
                delta = sum(x - agent.x for x in agent.buffer)
                agent.prev_x = agent.x
                agent.x = agent.x + ALPHA * delta
                agent.buffer.clear()

            agent.iteration += 1

            # ===== SEND =====
            if not agent.converged:
                for nbr in agent.neighbors:
                    await self.send(
                        Message(
                            to=nbr,
                            body=str(agent.send_value())
                        )
                    )
                    agent.cost += NEIGHBOR_MESSAGE_COST

            # ===== STOP CONDITION =====
            if (
                agent.prev_x is not None
                and abs(agent.x - agent.prev_x) < EPS
            ) or agent.iteration >= MAX_ITER:
                print(f"{agent.name} сошёлся к {agent.x}")
                agent.converged = True      # больше НЕ шлём сообщения
                await asyncio.sleep(0.5)   # даём сообщениям доехать
                await agent.stop()

    async def setup(self):
        self.x = random.randint(0, 100)
        self.prev_x = None
        self.buffer: list[float] = []
        self.neighbors: list[str] = []
        self.iteration = 0
        self.cost = 0
        self.converged = False

        print(f"{self.name} стартует с {self.x}")
        self.add_behaviour(self.ConsensusBehaviour())
        self.add_behaviour(self.SinkBehaviour())

    def send_value(self) -> float:
        return self.x


class CorruptedConsensusAgent(ConsensusAgent):
    def send_value(self) -> float:
        # искажаем сообщения
        return noisy(self.x, strength=0.15)

async def main():

    agents = []

    for i in range(NUM_AGENTS):
        if random.random() < 0.3:
            agent = CorruptedConsensusAgent(f"agent{i}@localhost", "password")
        else:
            agent = ConsensusAgent(f"agent{i}@localhost", "password")

        await agent.start()
        agents.append(agent)

    for i, agent in enumerate(agents):
        agent.neighbors = [
            str(agents[j].jid) for j in graph[i]
        ]

    true_avg = sum(a.x for a in agents) / NUM_AGENTS
    print(f"\nИстинное среднее = {true_avg}\n")

    tick = 0
    while any(a.is_alive() for a in agents):
        await asyncio.sleep(0.2)
        tick += 1

        if tick % 2 == 0:
            print("\n--- STATUS ---")
            for a in agents:
                print(
                    f"{a.name}: "
                    f"x={a.x:.3f}, "
                    f"iter={a.iteration}, "
                    f"alive={a.is_alive()}"
                )
    total_cost = sum(a.cost for a in agents)
    print(f"\nОбщая стоимость сообщений = {total_cost}")


if __name__ == "__main__":
    asyncio.run(main())
