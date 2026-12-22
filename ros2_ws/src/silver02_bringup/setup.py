from setuptools import find_packages, setup
import os
from glob import glob

package_name = "silver02_bringup"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        (os.path.join("share", package_name, "launch"), glob("launch/*.launch.py")),
        (os.path.join("share", package_name, "config"), glob("config/*.yaml")),
        (os.path.join("share", package_name, "urdf"), glob("urdf/*.urdf")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Silver 02 Team",
    maintainer_email="damien15-5@users.noreply.github.com",
    description="ROS 2 Humble bringup for Silver 02 test-lane trials",
    license="MIT",
)
