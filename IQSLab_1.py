from qiskit import QuantumCircuit, ClassicalRegister
from qiskit.primitives import StatevectorSampler
from qiskit.circuit.library import VBERippleCarryAdder

sampler = StatevectorSampler()

def run_counts(qc):
    result = sampler.run([qc], shots=1024).result()
    reg_name = qc.cregs[0].name
    return getattr(result[0].data, reg_name).get_counts()

def load_bits(qc, reg, bits):
    for i, bit in enumerate(reversed(bits)):
        if bit == "1":
            qc.x(reg[i])

qc1 = QuantumCircuit(3)
qc1.h(0)
qc1.cx(0, 1)
qc1.cx(1, 2)
qc1.measure_all()

print("GHZ")
print(qc1.draw(output="text"))
print(run_counts(qc1))

qc_toffoli = QuantumCircuit(3)
qc_toffoli.x(0)
qc_toffoli.x(1)

qc_toffoli.h(2)
qc_toffoli.cx(1, 2)
qc_toffoli.tdg(2)
qc_toffoli.cx(0, 2)
qc_toffoli.t(2)
qc_toffoli.cx(1, 2)
qc_toffoli.tdg(2)
qc_toffoli.cx(0, 2)
qc_toffoli.t(1)
qc_toffoli.t(2)
qc_toffoli.h(2)
qc_toffoli.cx(0, 1)
qc_toffoli.t(0)
qc_toffoli.tdg(1)
qc_toffoli.cx(0, 1)

qc_toffoli.measure_all()

print("Toffoli")
print(qc_toffoli.draw(output="text"))
print(run_counts(qc_toffoli))

qc_margolus = QuantumCircuit(3)
qc_margolus.x(0)
qc_margolus.x(1)

qc_margolus.h(2)
qc_margolus.t(2)
qc_margolus.cx(1, 2)
qc_margolus.tdg(2)
qc_margolus.cx(0, 2)
qc_margolus.t(2)
qc_margolus.cx(1, 2)
qc_margolus.tdg(2)
qc_margolus.h(2)

qc_margolus.measure_all()

print("Margolus")
print(qc_margolus.draw(output="text"))
print(run_counts(qc_margolus))

def vbe_adder_4bit(a_bits, b_bits):
    adder = VBERippleCarryAdder(4, kind="half")
    a = adder.qregs[0]
    b = adder.qregs[1]
    cout = adder.qregs[2]
    helper = adder.qregs[3]

    c = ClassicalRegister(5, "c")
    qc = QuantumCircuit(a, b, cout, helper, c)

    load_bits(qc, a, a_bits)
    load_bits(qc, b, b_bits)

    qc.compose(adder, qubits=[*a, *b, *cout, *helper], inplace=True)

    qc.measure(b[0], c[0])
    qc.measure(b[1], c[1])
    qc.measure(b[2], c[2])
    qc.measure(b[3], c[3])
    qc.measure(cout[0], c[4])

    return qc

a_bits = input("Уведіть перше 4-бітне число: ").strip()
b_bits = input("Уведіть друге 4-бітне число: ").strip()

qc_add = vbe_adder_4bit(a_bits, b_bits)

expected = format(int(a_bits, 2) + int(b_bits, 2), "05b")

print("VBE 4-bit adder")
print(qc_add.draw(output="text"))
print("Expected:", expected)
print("Measured:", run_counts(qc_add))