from setuptools import setup

setup(
    name="logistics_sim",
    version="0.1.0",
    packages=["logistics_sim"],
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/logistics_sim"]),
        ("share/logistics_sim", ["package.xml"]),
        ("share/logistics_sim/launch", ["launch/demo.launch.py"]),
        ("share/logistics_sim/urdf", ["urdf/robot.urdf"]),
    ],
    install_requires=["setuptools"],
    entry_points={"console_scripts": ["simulate = logistics_sim.node:main"]},
)
