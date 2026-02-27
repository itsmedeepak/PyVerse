import threading
import queue
import time
import random
import logging
from typing import Any, Dict, Optional
from abc import ABC, abstractmethod

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class MessageBus:
    """Thread-safe message bus for agent communication."""

    def __init__(self):
        self._queues: Dict[str, queue.Queue] = {}
        self._lock = threading.RLock()
        self._shutdown_event = threading.Event()

    def register_agent(self, agent_name: str) -> queue.Queue:
        """Register an agent and return its message queue."""
        with self._lock:
            if agent_name in self._queues:
                raise ValueError(f"Agent '{agent_name}' is already registered")
            self._queues[agent_name] = queue.Queue()
            return self._queues[agent_name]

    def unregister_agent(self, agent_name: str):
        """Unregister an agent."""
        with self._lock:
            self._queues.pop(agent_name, None)

    def send_message(self, sender: str, recipient: str, content: Any, timeout: float = 1.0):
        """Send a message from sender to recipient."""
        if self._shutdown_event.is_set():
            return

        with self._lock:
            if recipient not in self._queues:
                logger.warning(f"Message to unknown recipient '{recipient}' from '{sender}' ignored")
                return

            message = {
                "sender": sender,
                "recipient": recipient,
                "content": content,
                "timestamp": time.time()
            }

            try:
                self._queues[recipient].put(message, timeout=timeout)
            except queue.Full:
                logger.error(f"Message queue for '{recipient}' is full, message dropped")

    def shutdown(self):
        """Shutdown the message bus."""
        self._shutdown_event.set()
        with self._lock:
            for agent_queue in self._queues.values():
                # Clear any remaining messages
                while not agent_queue.empty():
                    try:
                        agent_queue.get_nowait()
                    except queue.Empty:
                        break

# Global message bus instance
message_bus = MessageBus()

class Agent(ABC, threading.Thread):
    """Base class for all agents with improved error handling and lifecycle management."""

    def __init__(self, name: str):
        super().__init__(daemon=True, name=f"Agent-{name}")
        self.name = name
        self._running = threading.Event()
        self._shutdown_event = threading.Event()
        self._message_queue: Optional[queue.Queue] = None
        self.logger = logging.getLogger(f"{__name__}.{name}")

    def start(self):
        """Start the agent."""
        try:
            self._message_queue = message_bus.register_agent(self.name)
            self._running.set()
            super().start()
            self.logger.info(f"Agent '{self.name}' started")
        except Exception as e:
            self.logger.error(f"Failed to start agent '{self.name}': {e}")
            raise

    def stop(self):
        """Stop the agent gracefully."""
        self.logger.info(f"Stopping agent '{self.name}'")
        self._shutdown_event.set()
        self._running.clear()

        if self._message_queue:
            # Clear any pending messages
            while not self._message_queue.empty():
                try:
                    self._message_queue.get_nowait()
                except queue.Empty:
                    break

        self.join(timeout=5.0)
        if self.is_alive():
            self.logger.warning(f"Agent '{self.name}' did not stop gracefully")

    def send(self, recipient: str, content: Any):
        """Send a message to another agent."""
        if not self._running.is_set():
            self.logger.warning(f"Agent '{self.name}' is not running, cannot send message")
            return
        message_bus.send_message(self.name, recipient, content)

    @abstractmethod
    def receive(self, msg: Dict[str, Any]):
        """Handle incoming message."""
        pass

    def run(self):
        """Main agent loop with proper error handling."""
        self.logger.info(f"Agent '{self.name}' entering main loop")

        while self._running.is_set() and not self._shutdown_event.is_set():
            try:
                # Wait for message with timeout to allow shutdown checks
                msg = self._message_queue.get(timeout=0.1)
                self.receive(msg)
                self._message_queue.task_done()

            except queue.Empty:
                continue  # No message, continue loop
            except Exception as e:
                self.logger.error(f"Error processing message in agent '{self.name}': {e}")
                # Continue processing other messages rather than crashing

        self.logger.info(f"Agent '{self.name}' exiting main loop")

# Agent that generates random numbers
class NumberAgent(Agent):
    def __init__(self, name: str, target: str):
        super().__init__(name)
        self.target = target

    def run(self):
        """Generate random numbers and send them to target agent."""
        super().run()  # Call parent run method for message processing

        # Additional behavior: generate numbers periodically
        while self._running.is_set() and not self._shutdown_event.is_set():
            try:
                num = random.randint(1, 10)
                self.logger.info(f"Generated number: {num}")
                print(f"🎲 {self.name} generated number: {num}")
                self.send(self.target, num)
                time.sleep(2)
            except Exception as e:
                self.logger.error(f"Error in NumberAgent {self.name}: {e}")
                time.sleep(1)  # Brief pause before retry

    def receive(self, msg: Dict[str, Any]):
        """Handle incoming messages."""
        self.logger.debug(f"NumberAgent {self.name} received: {msg}")

# Agent that adds received numbers
class SumAgent(Agent):
    def __init__(self, name: str):
        super().__init__(name)
        self.total = 0
        self._lock = threading.Lock()

    def receive(self, msg: Dict[str, Any]):
        """Handle incoming messages by adding numbers."""
        try:
            value = msg["content"]
            if not isinstance(value, (int, float)):
                self.logger.warning(f"Received non-numeric value: {value}")
                return

            with self._lock:
                self.total += value

            self.logger.info(f"Added {value} from {msg['sender']}, current total = {self.total}")
            print(f"➕ {self.name} received {value} from {msg['sender']}")
            print(f"   Current total = {self.total}")

        except KeyError:
            self.logger.error(f"Message missing 'content' key: {msg}")
        except Exception as e:
            self.logger.error(f"Error processing message in SumAgent {self.name}: {e}")

# Agent that monitors system status
class MonitorAgent(Agent):
    def __init__(self, name: str):
        super().__init__(name)

    def run(self):
        """Monitor system status periodically."""
        super().run()  # Call parent run method for message processing

        # Additional behavior: periodic status monitoring
        while self._running.is_set() and not self._shutdown_event.is_set():
            try:
                self.logger.info("System running smoothly...")
                print("👁️  System running smoothly...")
                time.sleep(5)
            except Exception as e:
                self.logger.error(f"Error in MonitorAgent {self.name}: {e}")
                time.sleep(1)

    def receive(self, msg: Dict[str, Any]):
        """Handle incoming messages."""
        self.logger.debug(f"MonitorAgent {self.name} received: {msg}")

def main():
    """Main function to run the agent system."""
    agents = []

    def cleanup_agents():
        """Clean up all agents on shutdown."""
        logger.info("Shutting down agents...")
        for agent in agents:
            try:
                agent.stop()
            except Exception as e:
                logger.error(f"Error stopping agent {agent.name}: {e}")

        # Shutdown message bus
        message_bus.shutdown()
        logger.info("All agents stopped")

    try:
        # Create agents
        sum_agent = SumAgent("SumAgent")
        num_agent1 = NumberAgent("NumberAgent1", "SumAgent")
        num_agent2 = NumberAgent("NumberAgent2", "SumAgent")
        monitor_agent = MonitorAgent("Monitor")

        agents = [sum_agent, num_agent1, num_agent2, monitor_agent]

        # Start all agents
        logger.info("Starting agents...")
        for agent in agents:
            agent.start()

        logger.info("Agent system running. Press Ctrl+C to stop.")

        # Keep main thread alive
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        logger.info("Received shutdown signal")
    except Exception as e:
        logger.error(f"Unexpected error in main: {e}")
    finally:
        cleanup_agents()


if __name__ == "__main__":
    main()
